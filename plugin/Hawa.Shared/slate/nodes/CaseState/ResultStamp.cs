public sealed record ResultStamp(Guid CaseId, long Revision, long Generation, string Session, string Field, int Steps, double PhysicalTime = 0);
