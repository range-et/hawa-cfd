public override bool Read(GH_IReader r) { if (r.ItemExists("native_case")) Guid.TryParse(r.GetString("native_case"), out caseId); document = 0; seenVersion = -1; return base.Read(r); }
