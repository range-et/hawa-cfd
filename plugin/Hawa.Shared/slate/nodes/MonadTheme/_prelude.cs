public static readonly MonadPalette Light = new(
    IsDark: false,
    Background: new(244, 242, 236),     // #F4F2EC Warm Paper
    Layer01: new(250, 249, 245),        // #FAF9F5 Warm White Sheet
    Layer02: new(234, 231, 223),        // #EAE7DF Warm Stone
    Layer03: new(221, 217, 206),        // #DDD9CE Warm Putty
    PrimaryText: new(18, 18, 16),       // #121210 Carbon Ink
    SecondaryText: new(90, 90, 86),     // #5A5A56 NASA Warm Gray
    DisabledText: new(112, 110, 104),   // #706E68 Warm Neutral Disabled
    Border: new(184, 180, 168),         // #B8B4A8 Warm Print Rule
    BorderSubtle: new(216, 212, 201),   // #D8D4C9 Warm Hairline Rule
    SignalInfo: new(0, 71, 171),        // #0047AB NASA Vehicle Blue Ink
    SignalWarning: new(133, 86, 0),     // #855600 Signal Ochre Ink
    SignalStart: new(26, 107, 55),      // #1A6B37 Signal Green Ink
    SignalEnd: new(94, 45, 156),        // #5E2D9C Signal Violet Ink
    SignalAlert: new(196, 0, 36));      // #C40024 Alert Red Ink
public static readonly MonadPalette Dark = new(
    IsDark: true,
    Background: new(13, 13, 12),        // #0D0D0C Carbon Ground
    Layer01: new(21, 21, 20),           // #151514 Dark Layer 01
    Layer02: new(30, 30, 28),           // #1E1E1C Dark Layer 02
    Layer03: new(40, 40, 37),           // #282825 Dark Layer 03
    PrimaryText: new(242, 240, 232),    // #F2F0E8 Warm White Ink
    SecondaryText: new(166, 164, 157),  // #A6A49D Technical Concrete
    DisabledText: new(129, 127, 120),   // #817F78 Warm Steel Disabled
    Border: new(56, 55, 52),            // #383734 Structural Grid Rule
    BorderSubtle: new(36, 36, 33),      // #242421 Hairline Row Rule
    SignalInfo: new(53, 134, 232),      // #3586E8 Signal Blue
    SignalWarning: new(224, 164, 25),   // #E0A419 Signal Amber
    SignalStart: new(47, 163, 94),      // #2FA35E Signal Green
    SignalEnd: new(155, 107, 224),      // #9B6BE0 Signal Violet
    SignalAlert: new(255, 82, 99));     // #FF5263 Alert Ink (Dark Ground)
