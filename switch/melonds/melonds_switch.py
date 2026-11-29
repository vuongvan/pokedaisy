"""The Switch build's copies of two melonDS 1.1 sources (PokeDaisy, docs/plans/switch-port.md): melonDS SRC_DIR -> OUT_DIR.
melonDS 1.1 still carries Switch code for its ARM64 recompiler, but it no longer builds (a size it stopped defining, a
header it doesn't include, a fault handler written for an older melonDS). The submodule is never edited: each file is
copied with the edits below, and an edit whose text isn't there any more stops the build, so a new melonDS is checked
against them by hand.

  - ARMJIT_A64/ARMJIT_Compiler.cpp: libnx's header, the program's start and the code memory's size (32 MB, melonDS's
    slice elsewhere); every step of making the code memory checked, a failure said in the log and the program stopped
    (asserts are compiled out in a release build, and a half-made code memory would crash later, unexplained); the
    pointer the destructor gives back cleared (the code memory is the compiler's own here).
  - ARMJIT_Memory.cpp: no fault handler (fast memory is off on the Switch: IsFastMemSupported says no, and register /
    unregister do nothing), a stale variable name fixed, and the DS memory's code-memory mapping checked like above.
The host starts the build without the recompiler when a start with it didn't get going (linux/switch_host.c)."""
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
// PokeDaisy's Switch build (switch/melonds/melonds_switch.py): no fault handler, fast memory is off here.
'''),
    ("bool success = memory.UnmapFromRange(", "bool success = nds.JIT.Memory.UnmapFromRange("),
    ('''bool ARMJIT_Memory::IsFastMemSupported()
{
#if defined(__APPLE__) || defined(__OpenBSD__)''', '''bool ARMJIT_Memory::IsFastMemSupported()
{
#if defined(__APPLE__) || defined(__OpenBSD__) || defined(__SWITCH__)'''),
    ('''void ARMJIT_Memory::RegisterFaultHandler()
{
#ifdef _WIN32''', '''void ARMJIT_Memory::RegisterFaultHandler()
{
#if defined(__SWITCH__)
#elif defined(_WIN32)'''),
    ('''void ARMJIT_Memory::UnregisterFaultHandler()
{
#ifdef _WIN32''', '''void ARMJIT_Memory::UnregisterFaultHandler()
{
#if defined(__SWITCH__)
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
