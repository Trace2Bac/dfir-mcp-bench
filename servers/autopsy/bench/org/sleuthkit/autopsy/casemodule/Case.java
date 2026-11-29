package org.sleuthkit.autopsy.casemodule;

import org.sleuthkit.datamodel.SleuthkitCase;

/**
 * Bench stand-in for Autopsy's Case class. McpServer (compiled unchanged from
 * the analysed commit) uses only these two methods of it, in updateCase():
 * getSleuthkitCase() and getDisplayName(). Autopsy's own Case needs the
 * NetBeans platform and the GUI, which the bench does not run.
 */
public class Case {

    private final SleuthkitCase sleuthkitCase;
    private final String displayName;

    public Case(SleuthkitCase sleuthkitCase, String displayName) {
        this.sleuthkitCase = sleuthkitCase;
        this.displayName = displayName;
    }

    public SleuthkitCase getSleuthkitCase() {
        return sleuthkitCase;
    }

    public String getDisplayName() {
        return displayName;
    }
}
