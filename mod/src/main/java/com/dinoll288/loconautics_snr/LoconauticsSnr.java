package com.dinoll288.loconautics_snr;

import net.neoforged.fml.common.Mod;

@Mod(LoconauticsSnr.MOD_ID)
public class LoconauticsSnr {
    public static final String MOD_ID = "loconautics_snr";

    public LoconauticsSnr() {
        // Texture-only mod. The assets under
        // src/main/resources/assets/loconautics/ override Loconautics' own
        // textures because this mod loads after it (see neoforge.mods.toml:
        // the loconautics dependency has ordering="AFTER"). No code needed.
    }
}
