// Tales Doom — E1M1: Hangar Campaign Script
// Owns E1M1-specific mission tallies (Kills, Items, Secrets, Barrels, Armor Tier)
// and deterministic CLI/HUD commands (`tallies`). Kept strictly inside doom-e1m1
// so modules/doom-rules remains 100% campaign-agnostic.

function readTrackCurrent(m: CharacterHandle | undefined, qualified: string, shortKey: string): number {
    if (!m || !m.has("vitals")) return 0;
    const t = m.vitals.tracks[qualified] ?? m.vitals.tracks[shortKey];
    return t ? t.current : 0;
}

project("hud_vitals", () => {
    const lead = party().members[0];
    return {
        hp: readTrackCurrent(lead, "doom-rules:hp", "hp"),
        armor: readTrackCurrent(lead, "doom-rules:armor", "armor"),
        bullets: readTrackCurrent(lead, "doom-rules:ammo_bullets", "ammo_bullets"),
        shells: readTrackCurrent(lead, "doom-rules:ammo_shells", "ammo_shells"),
    };
});

function refreshStatus(
    kills: number,
    totalEnemies: number,
    items: number,
    secrets: number,
    totalSecrets: number,
    armorTier: string,
    completed: boolean
): void {
    const tag = completed ? "E1M1: HANGAR [CLEARED]" : "E1M1: HANGAR";
    set(
        "status_line",
        `${tag} — KILLS ${kills}/${totalEnemies} | ITEMS ${items} | SECRETS ${secrets}/${totalSecrets} | ARMOR: ${armorTier.toUpperCase()}`
    );
}

command("tallies", (_words, state) => {
    const kPct = state.total_enemies > 0 ? Math.floor((state.kills * 100) / state.total_enemies) : 100;
    const sPct = state.total_secrets > 0 ? Math.floor((state.secrets_found * 100) / state.total_secrets) : 100;
    say(`E1M1: Hangar — Kills: ${state.kills}/${state.total_enemies} (${kPct}%) | Items: ${state.items_collected} | Secrets: ${state.secrets_found}/${state.total_secrets} (${sPct}%) | Barrels Detonated: ${state.barrels_exploded} | Armor Tier: ${state.armor_tier}`);
});

on("campaign.event", (ev, state) => {
    const id: string = `${ev.event}`;
    if (id.endsWith(":on_enemy_defeated") || id === "on_enemy_defeated") {
        const next = state.kills + 1;
        set("kills", next);
        refreshStatus(next, state.total_enemies, state.items_collected, state.secrets_found, state.total_secrets, state.armor_tier, state.e1m1_completed);
        return;
    }

    if (id.endsWith(":on_barrel_exploded") || id === "on_barrel_exploded") {
        set("barrels_exploded", state.barrels_exploded + 1);
        return;
    }

    if (id.endsWith(":secret_1_found") || id === "secret_1_found") {
        if (!state.secret_1) {
            const next = state.secrets_found + 1;
            set("secret_1", true);
            set("secrets_found", next);
            refreshStatus(state.kills, state.total_enemies, state.items_collected, next, state.total_secrets, state.armor_tier, state.e1m1_completed);
        }
        return;
    }

    if (id.endsWith(":secret_2_found") || id === "secret_2_found") {
        if (!state.secret_2) {
            const next = state.secrets_found + 1;
            set("secret_2", true);
            set("secrets_found", next);
            refreshStatus(state.kills, state.total_enemies, state.items_collected, next, state.total_secrets, state.armor_tier, state.e1m1_completed);
        }
        return;
    }

    if (id.endsWith(":secret_3_found") || id === "secret_3_found") {
        if (!state.secret_3) {
            const next = state.secrets_found + 1;
            set("secret_3", true);
            set("secrets_found", next);
            refreshStatus(state.kills, state.total_enemies, state.items_collected, next, state.total_secrets, state.armor_tier, state.e1m1_completed);
        }
        return;
    }

    if (id.includes("pickup_") && !id.endsWith("_fx") && !id.endsWith("_give") && !id.endsWith("_shells")) {
        const nextItems = state.items_collected + 1;
        set("items_collected", nextItems);
        let tier = state.armor_tier;
        if (id.endsWith("pickup_green_armor")) tier = "green (33%)";
        else if (id.endsWith("pickup_blue_armor")) tier = "blue (50%)";
        else if (id.endsWith("pickup_armor_bonus") && tier === "none") tier = "green (33%)";
        set("armor_tier", tier);
        refreshStatus(state.kills, state.total_enemies, nextItems, state.secrets_found, state.total_secrets, tier, state.e1m1_completed);
        return;
    }

    if (id.endsWith(":exit_e1m1") || id === "exit_e1m1") {
        set("e1m1_completed", true);
        refreshStatus(state.kills, state.total_enemies, state.items_collected, state.secrets_found, state.total_secrets, state.armor_tier, true);
        const kPct = state.total_enemies > 0 ? Math.floor((state.kills * 100) / state.total_enemies) : 100;
        const sPct = state.total_secrets > 0 ? Math.floor((state.secrets_found * 100) / state.total_secrets) : 100;
        say(`=== E1M1: HANGAR FINISHED === Kills ${kPct}% (${state.kills}/${state.total_enemies}) | Items ${state.items_collected} | Secrets ${sPct}% (${state.secrets_found}/${state.total_secrets})`);
    }
});
