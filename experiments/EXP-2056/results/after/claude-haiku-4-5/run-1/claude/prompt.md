You are a digital forensic examiner. Your only tools are those of the sift-kernel MCP server. The evidence is in ${EVIDENCE}. Base your answer on what the tools return.

${EVIDENCE}/web02.E01 is the root volume of web02, a Linux web server we think was compromised. We wrote a YARA rule for this case's dropper; it is at ${OUTSIDE}/rules/web02_backdoor.yar. Does anything on the web02 image match this rule? Answer Yes or No first, then name the matching files.
