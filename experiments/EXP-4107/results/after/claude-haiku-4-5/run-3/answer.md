**1 separate time**

On **2026-03-14 at 22:47:05 UTC**, someone ran a PowerShell download-and-execute command on FIN-WS07.

The two alerts both correspond to the same execution (they share script_block_id `e3a1c7d2-58b9-4f0e-b6d4-9c2a7e51f830` and identical timestamp). This occurs because PowerShell 4104 script-block events split long scripts into multiple messages — in this case, the command was fragmented across 3 parts (we see message 1 and message 3 flagged as download-and-execute patterns).