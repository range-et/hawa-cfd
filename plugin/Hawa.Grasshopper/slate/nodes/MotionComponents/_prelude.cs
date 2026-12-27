protected string kind=>GetType().Name=="RotationComponent"?"rotation":GetType().Name=="TranslationComponent"?"translation":"oscillation";
protected MotionComponent(string name,string nick,string k):base(name,nick,"Prescribed motion in physical units. Axis uses model coordinates. Ramp uses seconds.","03 Motion"){}
