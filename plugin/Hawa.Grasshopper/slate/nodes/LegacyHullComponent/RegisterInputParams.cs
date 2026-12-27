protected override void RegisterInputParams(GH_InputParamManager p) {
    p.AddNumberParameter("Length", "L", "Fixed hull length in meters", GH_ParamAccess.item, 8);
    p.AddNumberParameter("Volume", "V", "Fixed closed mesh volume in cubic meters", GH_ParamAccess.item, 6);
    p.AddNumberParameter("Bow fullness", "Bow", "Upstream taper exponent: 0.4 to 1.6", GH_ParamAccess.item, 0.8);
    p.AddNumberParameter("Stern fullness", "Stern", "Downstream taper exponent: 0.4 to 1.6", GH_ParamAccess.item, 0.8);
    p.AddNumberParameter("Beam / draft", "B/D", "Width to depth ratio: 1 to 3", GH_ParamAccess.item, 2);
    p.AddPointParameter("Deck center", "O", "Center of the flat deck in meters", GH_ParamAccess.item, new Point3d(8,6,5));
}
