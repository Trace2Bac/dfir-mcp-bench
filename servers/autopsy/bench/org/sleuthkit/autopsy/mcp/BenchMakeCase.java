package org.sleuthkit.autopsy.mcp;

import org.sleuthkit.datamodel.SleuthkitCase;
import org.sleuthkit.datamodel.SleuthkitJNI.CaseDbHandle.AddImageProcess;
import org.sleuthkit.datamodel.TskDataException;

/**
 * Bench helper for PoC fixtures: makes an Autopsy single-user case database
 * the way Autopsy does (SleuthkitCase.newCase, then The Sleuth Kit's add-image
 * process through JNI, with unallocated space added as Autopsy's AddImageTask
 * does). The C tool tsk_loaddb writes an older schema (8.4) that the Java
 * datamodel cannot open, so it is not a substitute.
 *
 * No ingest module runs: the database holds the data source, its volumes,
 * file systems and files, but no data artifacts or analysis results. A PoC
 * that needs those adds them itself (for example through the Blackboard API).
 *
 * Usage: BenchMakeCase DB_PATH IMAGE_PATH [TIMEZONE]
 */
public final class BenchMakeCase {

    private BenchMakeCase() { }

    public static void main(String[] args) throws Exception {
        if (args.length < 2) {
            System.err.println("usage: BenchMakeCase DB_PATH IMAGE_PATH [TIMEZONE]");
            System.exit(2);
        }
        String tz = args.length > 2 ? args[2] : "UTC";
        SleuthkitCase skCase = SleuthkitCase.newCase(args[0]);
        AddImageProcess process = skCase.makeAddImageProcess(tz, true, false, "");
        try {
            process.run(java.util.UUID.randomUUID().toString(), new String[]{args[1]}, 0);
        } catch (TskDataException ex) {
            // Non-critical errors: Autopsy's AddImageTask logs them and commits.
            System.err.println("non-critical add-image errors: " + ex.getMessage());
        } catch (Exception ex) {
            process.revert();
            throw ex;
        }
        long id = process.commit();
        System.out.println("data source " + id + " added to " + args[0]);
        skCase.close();
    }
}
