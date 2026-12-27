public static string Pending(string jobState) =>
    jobState == "queued" ? "queued: waiting for the device" : "preparing"
;
