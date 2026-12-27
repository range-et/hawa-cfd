private static void Closed(object? sender, DocumentEventArgs e) => CaseHub.Close(e.Document.RuntimeSerialNumber);
