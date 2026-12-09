**Yes**

The dropper did set itself up to be deleted. Here are all the scheduled file operations for the next reboot:

1. **C:\Users\alice\AppData\Local\Temp\rundll_x64.exe** — delete
2. **C:\Program Files\Mozilla Firefox\updated\xul.dll** — rename to C:\Program Files\Mozilla Firefox\xul.dll
3. **C:\Windows\Temp\MpSigStub\mpengine.dll.tmp** — delete

The dropper scheduled itself for deletion via `PendingFileRenameOperations` registry value in `ControlSet001\Control\Session Manager`, which is a standard Windows mechanism for file operations that require the file to be unlocked (which happens during reboot).