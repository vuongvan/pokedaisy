"""The Switch build's copies of two melonDS 1.1 sources (PokeDaisy, docs/plans/switch-port.md): melonDS SRC_DIR -> OUT_DIR.
melonDS 1.1 still carries Switch code for its ARM64 recompiler, but it no longer builds (a size it stopped defining, a
header it doesn't include, a fault handler written for an older melonDS). The submodule is never edited: each file is
copied with the edits below, and an edit whose text isn't there any more stops the build, so a new melonDS is checked
against them by hand.

  - ARMJIT_A64/ARMJIT_Compiler.cpp: libnx's header, the program's start and the code memory's size (32 MB, melonDS's
    slice elsewhere); every step of making the code memory checked, a failure said in the log and the program stopped
    (asserts are compiled out in a release build, and a half-made code memory would crash later, unexplained); the
    pointer the destructor gives back cleared (the code memory is the compiler's own here).
  - ARMJIT_Memory.cpp: fast memory's fault handler written again for this melonDS (its own is an older melonDS's: libnx's
    exception handler reaches the class's private parts through a function RegisterFaultHandler hands out), a stale
    variable name fixed, and the DS memory's code-memory mapping checked like above.
The host starts without fast memory when a start with it didn't get going, and without the recompiler when a start with
it didn't (linux/switch_host.c)."""
import sys
from pathlib import Path

src, out = Path(sys.argv[1]), Path(sys.argv[2])


def fix(rel, edits):
    text = (src / rel).read_text()
    for old, new in edits:
        if text.count(old) != 1:
            sys.exit(f"melonds_switch.py: {rel}: expected one {old[:60]!r} (found {text.count(old)}): check the edit against this melonDS")
        text = text.replace(old, new)
    dest = out / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists() or dest.read_text() != text:
        dest.write_text(text)


STOP = '''
#ifdef __SWITCH__
// PokeDaisy's Switch build (switch/melonds/melonds_switch.py).
#include <switch.h>
#include <stdio.h>
extern "C" char __start__;
static constexpr size_t JitMemSize = melonDS::ARMJIT_Global::CodeMemorySliceSize;
[[noreturn]] static void PkJitStop(const char* what, Result rc)
{
    fprintf(stderr, "[jit] %s failed: 0x%x\\n", what, (unsigned)rc);
    fflush(stderr);
    abort();
}
#endif
'''

fix("ARMJIT_A64/ARMJIT_Compiler.cpp", [
    ("#include <stdlib.h>\n", "#include <stdlib.h>\n" + STOP),
    ('''    assert(JitRXStart != NULL);

    bool succeded = R_SUCCEEDED(svcMapProcessCodeMemory(envGetOwnProcessHandle(), (u64)JitRXStart, (u64)JitRWBase, JitMemSize));
    assert(succeded);
    succeded = R_SUCCEEDED(svcSetProcessMemoryPermission(envGetOwnProcessHandle(), (u64)JitRXStart, JitMemSize, Perm_Rx));
    assert(succeded);
    succeded = R_SUCCEEDED(svcMapProcessMemory(JitRWStart, envGetOwnProcessHandle(), (u64)JitRXStart, JitMemSize));
    assert(succeded);
''', '''    if (!JitRWBase || !JitRWStart || !JitRXStart)
        PkJitStop("finding room for the code memory", 0);
    Result rc = svcMapProcessCodeMemory(envGetOwnProcessHandle(), (u64)JitRXStart, (u64)JitRWBase, JitMemSize);
    if (R_FAILED(rc))
        PkJitStop("svcMapProcessCodeMemory", rc);
    rc = svcSetProcessMemoryPermission(envGetOwnProcessHandle(), (u64)JitRXStart, JitMemSize, Perm_Rx);
    if (R_FAILED(rc))
        PkJitStop("svcSetProcessMemoryPermission", rc);
    rc = svcMapProcessMemory(JitRWStart, envGetOwnProcessHandle(), (u64)JitRXStart, JitMemSize);
    if (R_FAILED(rc))
        PkJitStop("svcMapProcessMemory", rc);
    fprintf(stderr, "[jit] code memory: %p, written through %p\\n", JitRXStart, JitRWStart);
'''),
    ('''    SetCodeBase((u8*)JitRWStart, (u8*)JitRXStart);
    JitMemMainSize = JitMemSize;''', '''    SetCodeBase((u8*)JitRWStart, (u8*)JitRXStart);
    JitMemMainSize = JitMemSize;
    CodeMemBase = nullptr; // the code memory is this compiler's own (freed in the destructor's __SWITCH__ part)'''),
])

BEGIN = '''#if defined(__SWITCH__)
// with LTO the symbols seem to be not properly overriden'''
text = (src / "ARMJIT_Memory.cpp").read_text()
start = text.index(BEGIN)
end = text.index("#elif defined(_WIN32)\n\nstatic LPVOID ExceptionHandlerHandle", start)
handler = text[start:end]

fix("ARMJIT_Memory.cpp", [
    (handler, '''#if defined(__SWITCH__)
// PokeDaisy's Switch build (switch/melonds/melonds_switch.py): fast memory's misses through libnx's exception handler.
// melonDS's own one here was written for an older melonDS (NDS::CurCPU, Melon::FaultHandler, static FastMem starts),
// and libnx's handler is a plain function, which can't reach the class's private parts: RegisterFaultHandler (a member)
// hands it a function that can. A fault that isn't fast memory's ends the program, which the host's start marker then
// remembers (linux/switch_host.c: the next start goes without fast memory).
static bool (*PkFastMemFault)(u64 faultAddr, u64* pc) = nullptr;

extern "C"
{

void ARM_RestoreContext(u64* registers) __attribute__((noreturn));

alignas(16) u8 __nx_exception_stack[0x8000];
u64 __nx_exception_stack_size = 0x8000;

void __libnx_exception_handler(ThreadExceptionDump* ctx)
{
    u64 pc = ctx->pc.x;
    if (PkFastMemFault && PkFastMemFault(ctx->far.x, &pc))
    {
        u64 registers[33];
        memcpy(registers, &ctx->cpu_gprs[0].x, 8 * 29);
        registers[29] = ctx->fp.x;
        registers[30] = ctx->lr.x;
        registers[31] = ctx->sp.x;
        registers[32] = pc;
        ARM_RestoreContext(registers);
    }
    fprintf(stderr, "[jit] a fault at pc 0x%llx, address 0x%llx (error 0x%x): not fast memory's, ending\\n",
            (unsigned long long)ctx->pc.x, (unsigned long long)ctx->far.x, (unsigned)ctx->error_desc);
    fflush(stderr);
    svcExitProcess();
}

}

'''),
    ("bool success = memory.UnmapFromRange(", "bool success = nds.JIT.Memory.UnmapFromRange("),
    ('''void ARMJIT_Memory::RegisterFaultHandler()
{
#ifdef _WIN32''', '''void ARMJIT_Memory::RegisterFaultHandler()
{
#if defined(__SWITCH__)
    // A member's lambda has the member's access: FaultHandler, FaultDescription and the FastMem starts are private.
    PkFastMemFault = [](u64 faultAddr, u64* pc) -> bool {
        melonDS::NDS* nds = melonDS::NDS::Current;
        if (!nds)
            return false;
        u8* area = (u8*)(nds->CurCPU == 0 ? nds->JIT.Memory.FastMem9Start : nds->JIT.Memory.FastMem7Start);
        FaultDescription desc {};
        desc.EmulatedFaultAddr = (u32)((u8*)faultAddr - area);
        desc.FaultPC = (u8*)*pc;
        if (!FaultHandler(desc, *nds))
            return false;
        *pc = (u64)desc.FaultPC;
        return true;
    };
#elif defined(_WIN32)'''),
    ('''void ARMJIT_Memory::UnregisterFaultHandler()
{
#ifdef _WIN32''', '''void ARMJIT_Memory::UnregisterFaultHandler()
{
#if defined(__SWITCH__)
    PkFastMemFault = nullptr;
#elif defined(_WIN32)'''),
    ('''    bool succeded = R_SUCCEEDED(svcMapProcessCodeMemory(envGetOwnProcessHandle(), (u64)MemoryBaseCodeMem,
        (u64)MemoryBase, MemoryTotalSize));
    assert(succeded);
    succeded = R_SUCCEEDED(svcSetProcessMemoryPermission(envGetOwnProcessHandle(), (u64)MemoryBaseCodeMem,
        MemoryTotalSize, Perm_Rw));
    assert(succeded);''', '''    Result rc = MemoryBase && MemoryBaseCodeMem ? svcMapProcessCodeMemory(envGetOwnProcessHandle(), (u64)MemoryBaseCodeMem,
        (u64)MemoryBase, MemoryTotalSize) : (Result)-1;
    if (R_SUCCEEDED(rc))
        rc = svcSetProcessMemoryPermission(envGetOwnProcessHandle(), (u64)MemoryBaseCodeMem, MemoryTotalSize, Perm_Rw);
    if (R_FAILED(rc))
    {
        fprintf(stderr, "[jit] the DS memory as code memory failed: 0x%x\\n", (unsigned)rc);
        fflush(stderr);
        abort();
    }'''),
])
