protected override void ReadDocument(RhinoDoc doc, BinaryArchiveReader archive, FileReadOptions options)
{
    string json = archive.ReadString(); if (json.Length > 0) try { CaseHub.Restore(doc.RuntimeSerialNumber, json); } catch (Exception e) { RhinoApp.WriteLine("Hawa case was not restored: " + e.Message); }
}
