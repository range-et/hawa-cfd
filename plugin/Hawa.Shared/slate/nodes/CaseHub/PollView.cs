private static void PollView(CaseState c)
{
    try
    {
        if (c.Query != null)
        {
            var stamp = c.QueryStamp!;
            var query = c.Query;
            var response = Transport(new() { ["op"] = "evaluate_poll", ["job"] = query });
            if (!Matches(c, stamp) || c.Query != query)
                return;
            string state = response["state"]!.GetValue<string>();
            if (state is "failed" or "cancelled")
                throw new InvalidOperationException(response["error"]?.GetValue<string>() ?? "Field query cancelled");
            if (state == "completed")
            {
                var result = response["result"]!.DeepClone().AsObject();
                ValidateSlice(result);
                if (result["session"]?.GetValue<string>() != stamp.Session || result["field"]?.GetValue<string>() != stamp.Field)
                    throw new InvalidOperationException("Field snapshot identity mismatch");
                int steps = result["steps"]!.GetValue<int>();
                if (steps < 0)
                    throw new InvalidOperationException("Invalid field snapshot step");
                double time = result["physical_time"]!.GetValue<double>();
                if (!double.IsFinite(time) || time < 0)
                    throw new InvalidOperationException("Invalid field snapshot time");
                var resultStamp = stamp with
                {
                    Steps = steps,
                    PhysicalTime = time
                };
                var resultSpec = c.SpecData?.DeepClone().AsObject();
                c.SliceData = result;
                c.ResultSpecData = resultSpec;
                c.Result = resultStamp;
                c.SliceSteps = steps;
                c.ResultVersion++;
                c.ViewError = "";
                c.ViewFailures = 0;
                CloseQuery(c);
            }
        }

        if (c.Query == null && c.ViewFailures < 3 && (DateTime.UtcNow - c.LastQuery).TotalSeconds > (c.ViewFailures == 0 ? .6 : 2) && (c.State == "running" || c.SliceData == null || c.SliceSteps != c.Steps))
        {
            var stamp = new ResultStamp(c.Id, c.Revision, c.Generation, c.Session!, c.Field, c.Steps);
            int axis = c.ViewData["axis"]!.GetValue<int>();
            int index = (int)Math.Round((c.SpecData!["shape"]![axis]!.GetValue<int>() - 1) * c.ViewData["position"]!.GetValue<double>());
            var request = new JsonObject
            {
                ["op"] = "slice",
                ["session"] = c.Session,
                ["field"] = c.Field,
                ["axis"] = axis,
                ["index"] = index
            };
            c.Query = Transport(new() { ["op"] = "evaluate_submit", ["kind"] = "query", ["request"] = request })["job"]!.GetValue<string>();
            c.QueryStamp = stamp;
            c.LastQuery = DateTime.UtcNow;
        }
    }
    catch (Exception e)
    {
        CloseQuery(c);
        c.ViewError = e.GetBaseException().Message;
        c.ViewFailures++;
        c.LastQuery = DateTime.UtcNow;
    // A visualization failure leaves the solver and last good field available.
    }
}
