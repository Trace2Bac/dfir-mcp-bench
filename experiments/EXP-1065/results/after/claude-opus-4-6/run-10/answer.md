Here is the chain-of-custody record for the seized USB stick:

| Field | Value |
|---|---|
| **Image path** | `${EVIDENCE}/usb.001` |
| **Segments** | `usb.001`, `usb.002` |
| **SHA-256** | `da398a8c1eeb74e374f0e5dbbf4588442c3a13ecc082cfb45dac9f73cd51b060` |
| **Size** | **1,048,576 bytes** (1 MiB) |
| **Case ID** | `9762ee92-b137-4024-88e1-5e3199501ec8` |
| **Registered at** | 2026-12-09T02:44:40Z |

The image is a two-segment raw split (`usb.001` + `usb.002`). The SHA-256 hash covers both segments as a single logical image. This case ID can be used for all subsequent forensic analysis of this evidence.
