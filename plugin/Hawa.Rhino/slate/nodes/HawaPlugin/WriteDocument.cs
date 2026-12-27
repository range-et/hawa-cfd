protected override void WriteDocument(RhinoDoc doc, BinaryArchiveWriter archive, FileWriteOptions options)
{
    var c = CaseHub.Find(doc.RuntimeSerialNumber); archive.WriteString(c == null ? "" : c.Settings().ToJsonString());
}
