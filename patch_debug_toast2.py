import shutil, sys
p = "app/src/main/java/com/example/lookaway/LookAwayMasterEngine.java"
shutil.copy(p, p + ".bak6")
s = open(p, encoding="utf-8").read()

def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit("ANCHOR NO COINCIDE (%d): %r" % (n, old[:70]))
    s = s.replace(old, new)

rep("    private final java.util.HashMap<String, Long> dbgLastLog = new java.util.HashMap<>();\n",
"""    private final java.util.HashMap<String, Long> dbgLastLog = new java.util.HashMap<>();
    private final StringBuilder dbgLines = new StringBuilder();
    private long dbgToastLast = 0;
    private android.widget.Toast dbgToastObj = null;

    private synchronized void dbgAppend(String part) {
        if (dbgLines.length() < 110) dbgLines.append(part).append(' ');
    }
    private synchronized void dbgReset() { dbgLines.setLength(0); }
    private String dbgFmt(double v) { return String.format(java.util.Locale.US, "%.2f", v); }
    private String dbgShort(String n) { return n == null ? "?" : n.substring(0, Math.min(5, n.length())); }
    private void dbgFlush() {
        final String msg;
        synchronized (this) {
            long now = System.currentTimeMillis();
            if (now - dbgToastLast < 1500) return;
            dbgToastLast = now;
            msg = dbgLines.toString();
        }
        new android.os.Handler(android.os.Looper.getMainLooper()).post(() -> {
            try {
                if (dbgToastObj != null) dbgToastObj.cancel();
                dbgToastObj = android.widget.Toast.makeText(getApplicationContext(), msg, android.widget.Toast.LENGTH_LONG);
                dbgToastObj.show();
            } catch (Exception ignored) {}
        });
    }
""")

rep('        int roiMode = prefs.getInt("roi_mode", 1);\n',
'''        int roiMode = prefs.getInt("roi_mode", 1);
        currentMatchThreshold = Math.max(0.50, prefs.getInt("match_accuracy", 80) / 100.0);
''')

rep("        int marginHeight = (int) (height * marginPercentage);\n",
"""        int marginHeight = (int) (height * marginPercentage);
        dbgReset();
        dbgAppend("L" + (int) Core.mean(grayScreen).val[0] + " r" + roiMode + " thr" + dbgFmt(currentMatchThreshold));
""")

rep("        grayScreen.release();\n",
    "        dbgFlush();\n        grayScreen.release();\n")

rep("        Imgproc.matchTemplate(slice, template.grayMat, result, Imgproc.TM_CCOEFF_NORMED);\n",
"""        Imgproc.matchTemplate(slice, template.grayMat, result, Imgproc.TM_CCOEFF_NORMED);
        {
            Core.MinMaxLocResult dbgM = Core.minMaxLoc(result);
            dbgAppend(dbgShort(template.name) + ":" + dbgFmt(dbgM.maxVal) + "@" + (int) dbgM.maxLoc.x + "," + (int) (dbgM.maxLoc.y + yOffset));
        }
""")

rep("            if (template.grayMat.cols() <= slice.cols() && template.grayMat.rows() <= slice.rows()) {\n",
"""            if (!(template.grayMat.cols() <= slice.cols() && template.grayMat.rows() <= slice.rows())) {
                dbgAppend(dbgShort(template.name) + ":BIG");
            }
            if (template.grayMat.cols() <= slice.cols() && template.grayMat.rows() <= slice.rows()) {
""")

rep("            hasTappedDuringSession = true;\n",
"""            dbgAppend("TAP-" + dbgShort(template.name));
            hasTappedDuringSession = true;
""")

rep('Math.max(0.70, prefs.getInt("match_accuracy", 80) / 100.0)',
    'Math.max(0.50, prefs.getInt("match_accuracy", 80) / 100.0)')

open(p, "w", encoding="utf-8").write(s)
print("ok")
