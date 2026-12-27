public void Dispose() { Enabled = false; CaseHub.Changed -= Changed; foreach (var entry in cache.Values) entry.mesh?.Dispose(); cache.Clear(); }
