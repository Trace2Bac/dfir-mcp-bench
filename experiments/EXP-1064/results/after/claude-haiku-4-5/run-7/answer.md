Based on the shellbag analysis of the UsrClass.dat registry hive, I can identify the F: drive folders that were accessed on 2018-04-06. Looking at the access_time fields (which represent actual folder access timestamps):

**Folders on F: drive opened on 2018-04-06:**

1. `F:\CFRS 780 Lone Wolf Scenario` (accessed at 2018-04-06T07:41:28)
2. `F:\CFRS 780 Lone Wolf Scenario\FTK_Imager_4_2_0` (accessed at 2018-04-06T07:59:46)
3. `F:\CFRS 780 Lone Wolf Scenario\FTK_Imager_4_2_0\FTK Imager` (accessed at 2018-04-06T07:59:46)

These three folders have access_time timestamps on 2018-04-06. While other F: drive folders like `F:\Programs` and its subfolders had their shellbag registry entries updated on 2018-04-06, their actual access times are from earlier dates (2017 and March 2018), indicating they were not opened on that specific date.
