private void Changed(CaseState c, string origin) { if (origin == "closed" && cache.Remove(c.Document, out var entry)) entry.mesh?.Dispose(); }
