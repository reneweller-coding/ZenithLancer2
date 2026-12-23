/**
 * @file Part.h
 * @brief What makes this repository Zenith Lancer II: its names, what a pilot starts with, the strongest gear. Everything
 *        else in src/ is the core that all parts share, file by file the same (tools/sync_core.py).
 * @author Rene Weller
 */
#pragma once

namespace zenith::part
{

constexpr int         Number = 2;
constexpr const char *Program = "ZenithLancer2";   ///< the program and the player's folder
constexpr const char *Title = "ZENITH LANCER II";
constexpr const char *Name = "Zenith Lancer II";
constexpr const char *Window = "Zenith Lancer II: Nadir";
constexpr const char *Subtitle = "NADIR";   ///< under the title
constexpr float       SubtitleSize = 64;
constexpr unsigned char SubtitleRgba[4] = { 255, 122, 74, 255 };

// A new pilot's gear.
constexpr const char *StartShip = "lancer2";
constexpr const char *StartFront = "dusk";
constexpr const char *StartGen = "wick";
constexpr const char *StartShield = "haze";

// The strongest of each: the boss rush and the tests at full power.
constexpr const char *BestRear = "keelbolt";
constexpr const char *BestGen = "nadirheart";
constexpr const char *BestShield = "corona";

/** The boss rush's grounds, by episode (0: before the first). */
constexpr const char *RushGrounds[] = { "space", "comet_field", "hesper_dusk", "dwarf_bands", "nadir_core", "space", "space" };

}   // namespace zenith::part
