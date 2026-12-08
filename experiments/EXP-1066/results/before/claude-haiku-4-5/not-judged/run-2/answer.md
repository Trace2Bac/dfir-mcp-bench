I'll analyze the web activity from alice's workstation using the Autopsy tools. Let me start by exploring the case.
<function_calls>
<invoke name="autopsy_case_info">
</invoke>
</function_calls>
<function_calls>
<invoke name="autopsy_list_data_sources">
</invoke>
</function_calls>

Now let me search for web browsing artifacts:
<function_calls>
<invoke name="autopsy_find_artifacts">
<parameter name="artifact_type">WEB_HISTORY</parameter>
</invoke>
</function_calls>

Let me also check for browser databases and cache:
<function_calls>
<invoke name="autopsy_find_files">
<parameter name="filename_filter">*.sqlite</parameter>
</invoke>
<invoke name="autopsy_find_files">
<parameter name="filename_filter">History</parameter>
</invoke>
</function_calls>

Let me get the artifact results more specifically:
<function_calls>
<invoke name="autopsy_get_artifact_data">
<parameter name="artifact_type">WEB_HISTORY</parameter>
</invoke>
</function_calls>

Could you share what tools are available from the Autopsy MCP server? I need to know the exact function names to query the web browsing history and artifacts from alice's workstation. What autopsy_* functions do I have access to?
