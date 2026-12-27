private static void Drain(object? sender, EventArgs args)
{
    if (draining)
        return;
    draining = true;
    try
    {
        var ready = new List<(GH_Component Component, Entry Entry)>();
        foreach (var item in pending.ToArray())
        {
            var c = item.Key;
            var e = item.Value;
            bool current;
            try
            {
                current = c.OnPingDocument() == e.Document && global::Grasshopper.Instances.DocumentServer.Any(d =>
                    ReferenceEquals(d, e.Document)
                ) && !c.Locked && e.Current();
            }
            catch (Exception ex)
            {
                pending.Remove(c);
                c.AddRuntimeMessage(GH_RuntimeMessageLevel.Error, "Refresh identity: " + ex.GetBaseException().Message);
                continue;
            }

            if (!current)
            {
                pending.Remove(c);
                continue;
            }

            if (!GH_Document.EnableSolutions || !e.Document.Enabled || e.Document.SolutionDepth != 0 || Clock() < e.Due)
                continue;
            pending.Remove(c);
            ready.Add((c, e));
        }

        foreach (var group in ready.GroupBy(x =>
            x.Entry.Document
        ))
        {
            // Expire outside a solution, then solve once for the whole group.
            // New requests registered by that solution stay in the registry.
            solved.Clear();
            try
            {
                foreach (var item in group)
                    item.Component.ExpireSolution(false);
                group.Key.NewSolution(false);
            }
            catch (Exception ex)
            {
                foreach (var item in group)
                {
                    item.Component.Message = "refresh failed";
                    item.Component.AddRuntimeMessage(GH_RuntimeMessageLevel.Error, ex.GetBaseException().Message);
                }
                continue;
            }

            // If Grasshopper aborted or skipped solving a scheduled component
            // without throwing (#122), retain its poll so the next tick retries
            // rather than stalling with empty outputs and PendingCount == 0.
            foreach (var item in group)
            {
                var c = item.Component;
                var e = item.Entry;
                if (c is not HawaComponent || solved.Contains(c) || pending.ContainsKey(c))
                    continue;
                bool stillCurrent;
                try
                {
                    stillCurrent = c.OnPingDocument() == e.Document && global::Grasshopper.Instances.DocumentServer.Any(d =>
                        ReferenceEquals(d, e.Document)
                    ) && !c.Locked && e.Current();
                }
                catch (Exception ex)
                {
                    c.AddRuntimeMessage(GH_RuntimeMessageLevel.Error, "Refresh identity: " + ex.GetBaseException().Message);
                    continue;
                }
                if (stillCurrent)
                    pending[c] = new(e.Document, e.Current, Clock() + Math.Max(e.Delay, 0), e.Delay);
            }
        }
    }
    finally
    {
        solved.Clear();
        draining = false;
        UnsubscribeIfEmpty();
    }
}
