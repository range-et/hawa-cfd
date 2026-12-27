public static string Save(uint doc) => Get(doc).Settings().ToJsonString();
