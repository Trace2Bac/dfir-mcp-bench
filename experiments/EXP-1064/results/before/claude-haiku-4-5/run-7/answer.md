Based on the shellbag data returned, I can see the folder access history tracked by Windows. However, reviewing all the entries:

1. **No F: drive folders found** - The shellbag entries show access to D:\, C:\, and various cloud storage folders (OneDrive, Dropbox, Box Sync, Google Drive), but no F: drive paths are present.

2. **No 2018-04-06 timestamps** - The most recent "last_write" timestamps in the data are from 2018-04-05. The entries with the latest dates (2018-04-05) are:
   - `last_write": "2018-04-05T02:13:26.843024+00:00"`
   - `last_write": "2018-04-05T06:06:37.498430+00:00"`
   - `last_write": "2018-04-05T02:39:06.310742+00:00"`

None of the shellbag entries show any activity on 2018-04-06, and there are no F: drive folder entries at all.

**Answer: None**

There were no folders on the F: drive opened by user jcloudy on 2018-04-06, based on the shellbag analysis of the UsrClass.dat registry hive.
