// Copied from phactory at commit 7f631bcf215b42798e859f74613633bfb52054ea on 24 December 2026, unchanged. See README.md here.

// src/draw.rs
// lines 28 to 38
pub const K_ACTIVE: (u8, u8, u8) = (43, 183, 253);
pub const K_BLOCKED: (u8, u8, u8) = (251, 183, 41);
pub const K_DONE: (u8, u8, u8) = (41, 201, 121);
pub const K_POPUP: (u8, u8, u8) = (197, 141, 251);
const KEYS: [(u8, u8, u8); 4] = [K_ACTIVE, K_BLOCKED, K_DONE, K_POPUP];
pub const GREY: (u8, u8, u8) = (88, 88, 92);
/// A tab that is not in front.
const NUMBER: Rgb = (112, 112, 120);
pub const NAME: Rgb = (176, 176, 186);
pub const DIM: (u8, u8, u8) = (150, 150, 150);
pub const BRIGHT: (u8, u8, u8) = (230, 230, 230);

// lines 95 to 99
/// The two colours that mean neon: what a program draws in exactly these, the
/// shader gives the theme's turning colours and a light. The deep one is the
/// first at 0.3, for a ground under it. Elsewhere they are the theme's purple.
pub const NEON: Rgb = (184, 44, 255);
pub const NEON_DEEP: Rgb = (55, 13, 77);

// lines 382 to 392
pub fn state_color(st: &str) -> (u8, u8, u8) {
    match st {
        "working" => (79, 163, 255),
        "blocked" => K_BLOCKED,
        "done" => K_DONE,
        "idle" => (138, 138, 138),
        "error" => (255, 92, 92),
        "unknown" => (180, 140, 255),
        _ => (108, 108, 108),
    }
}

// lines 395 to 411
pub fn mark(st: &str, ascii: bool) -> &'static str {
    match (st, ascii) {
        ("working", false) => "◐",
        ("blocked", false) => "▲",
        ("done", false) => "●",
        ("idle", false) => "○",
        ("error", false) => "✕",
        ("unknown", _) => "?",
        (_, false) => "·",
        ("working", true) => "*",
        ("blocked", true) => "!",
        ("done", true) => "+",
        ("idle", true) => "o",
        ("error", true) => "x",
        (_, true) => ".",
    }
}

// lines 681 to 681
            ("working", false) => ["◐", "◓", "◑", "◒"][self.spin % 4],

// src/look.rs
// lines 53 to 53
pub const MOVE: u32 = 200;

// lines 67 to 71
const THEMES: [[Rgb; 3]; 3] = [
    [(168, 112, 255), (0, 176, 255), (255, 94, 135)], // purple, blue, hot pink: the stops of his glow shader, the purple a little deeper
    [(43, 183, 253), (255, 92, 143), (168, 128, 255)], // the owner's blue, pink and purple
    [(200, 225, 255), (120, 180, 255), (190, 180, 255)],
];

// lines 166 to 170
/// How far something has moved after `u` of its time: at once, then settling.
/// The one curve of everything that moves, here and in the shader.
pub fn ease(u: f64) -> f64 {
    1.0 - (1.0 - u.clamp(0.0, 1.0)).powi(4)
}
