#include <stdint.h>

/* Reset-initialized, uncached. The widget owns the sampled frame identity and
 * serial. Only the DMA11 submission hook advances the two submission fields. */
struct e081_rate_state {
    uint32_t completed_modes, bank, version, serial, submitted_serial, submissions;
};
static volatile struct e081_rate_state *const rate_state =
    (volatile struct e081_rate_state *)0xaf09b4d8;
