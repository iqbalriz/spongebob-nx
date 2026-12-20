// spongebob-nx (2026-12-20): the PC build's generated-code checks for a game's other modules.
//
// On the PC a game's other guest modules (SpongeBob's lvloader.xex and global.xex, a manifest's [[modules]]) are shared
// libraries (REXGLUE_MODULE_LIBRARY_TYPE SHARED, generated/dll_targets.cmake), and a DLL cannot reach the exe's globals.
// The checks the post-codegen steps leave in PC builds (src/cpu/banjo_codegen_checks.cpp: read-only constants,
// flush-mode flow, the r1 mirror, link-register write-backs, stack and call-reload forwarding, promoted indirect calls,
// the indirect-call census) refer to counters and reporters defined in the exe, so renut_lvloader.dll did not link.
// This file gives each module its own: the same counters and the same "[enhancements] DIFFERENCE" log lines (through
// the runtime's logger, which the modules share with the exe), so the checks still run in module code. The indirect-call
// census stays off in modules (its table and cvar are the exe's). Not built on the Switch: there the modules are linked
// into the NRO (STATIC) and the Switch's generated code has none of these checks.

#include <atomic>
#include <cstdint>

#include <rex/logging.h>

namespace {
std::atomic<unsigned> g_mismatches{0};

// Each kind of difference: the first 16 logged (banjo_codegen_checks.cpp logs the first 16 of each kind too).
bool Report() {
  return g_mismatches.fetch_add(1, std::memory_order_relaxed) < 16;
}
}  // namespace

extern "C" {
volatile unsigned long long g_rex_ro_checked = 0;
volatile unsigned long long g_rex_promoted_calls = 0;
unsigned char g_rex_indirect_census = 0;
volatile unsigned long long g_rex_flush_flow_checked = 0;
volatile unsigned long long g_rex_r1_checked = 0;
volatile unsigned long long g_rex_lr_write_checked = 0;
volatile unsigned long long g_rex_stack_fwd_checked = 0;
volatile unsigned long long g_rex_call_fwd_checked = 0;

void RexFlushFlowMismatch(int on) noexcept {
  if (Report())
    REXLOG_ERROR("[enhancements] DIFFERENCE (module): flush-mode flow: a check proven redundant had to switch the mode "
                 "{} (return address {})",
                 on ? "on" : "off", static_cast<const void*>(__builtin_return_address(0)));
}

void RexR1Mismatch(unsigned long long expected, unsigned long long got) noexcept {
  if (Report())
    REXLOG_ERROR("[enhancements] DIFFERENCE (module): r1 mirror: a callee returned with r1 {:#x}, the caller's mirror "
                 "holds {:#x} (return address {})",
                 got, expected, static_cast<const void*>(__builtin_return_address(0)));
}

void RexLrWriteMismatch(unsigned long long held, unsigned long long written) noexcept {
  if (Report())
    REXLOG_ERROR("[enhancements] DIFFERENCE (module): link-register write-back proven redundant: ctx.lr {:#x}, the "
                 "epilogue writes {:#x} (return address {})",
                 held, written, static_cast<const void*>(__builtin_return_address(0)));
}

[[gnu::noinline]] void RexStackFwdMismatch(unsigned address) noexcept {
  if (Report())
    REXLOG_ERROR("[enhancements] DIFFERENCE (module): stack forwarding: the vector load of the stack slot at {:08X} "
                 "does not read the four words its stores wrote (return address {})",
                 address, static_cast<const void*>(__builtin_return_address(0)));
}

[[gnu::noinline]] void RexCallFwdMismatch(unsigned address, unsigned long long kept, unsigned long long loaded) noexcept {
  if (Report())
    REXLOG_ERROR("[enhancements] DIFFERENCE (module): call reload forwarding: the reload of {:08X} after a call reads "
                 "{:X}, the value kept from before the call is {:X} (return address {})",
                 address, loaded, kept, static_cast<const void*>(__builtin_return_address(0)));
}

void RexRoMismatch(unsigned address) noexcept {
  if (Report())
    REXLOG_ERROR("[enhancements] DIFFERENCE (module): read-only constants: guest memory at {:08X} does not hold the "
                 "constant the generated code uses",
                 address);
}

void RexPromotedMismatch(unsigned target) noexcept {
  if (Report())
    REXLOG_ERROR("[enhancements] DIFFERENCE (module): a promoted indirect call went to {:08X}", target);
}

void RexIndirectCensus(unsigned, unsigned, unsigned) noexcept {}
}
