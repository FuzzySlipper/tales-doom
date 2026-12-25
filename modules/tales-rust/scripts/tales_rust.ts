// Tales of Rust — Mars Bot Squad Campaign Script
// Owns mission tallies, modular bot part-damage RPG resolution, field repair
// commands, and kill-rupture / detonation FX cues, keeping modules/doom-rules
// completely campaign-agnostic.

interface BotPartSpec {
    readonly id: Ids["condition"];
    readonly localId: string;
    readonly shortTag: string;
    readonly label: string;
    readonly penalty: string;
    readonly isLimb: boolean;
}

const BOT_PARTS: readonly BotPartSpec[] = [
    {
        id: "tales-rust:part_optics_cracked",
        localId: "part_optics_cracked",
        shortTag: "OPTICS",
        label: "Cracked Optics Array",
        penalty: "-3 Nerve, -1 Reflex",
        isLimb: false,
    },
    {
        id: "tales-rust:part_right_arm_blown",
        localId: "part_right_arm_blown",
        shortTag: "R-ARM",
        label: "Sheared Weapon Arm Actuator",
        penalty: "-3 Reflex, -2 Grit",
        isLimb: true,
    },
    {
        id: "tales-rust:part_left_arm_blown",
        localId: "part_left_arm_blown",
        shortTag: "L-ARM",
        label: "Damaged Stabilizer Arm",
        penalty: "-2 Reflex, -2 Tech",
        isLimb: true,
    },
    {
        id: "tales-rust:part_leg_actuator_damaged",
        localId: "part_leg_actuator_damaged",
        shortTag: "LEGS",
        label: "Blown Leg Servo",
        penalty: "-3 Reflex, -1 Grit",
        isLimb: true,
    },
    {
        id: "tales-rust:part_chassis_breached",
        localId: "part_chassis_breached",
        shortTag: "CORE",
        label: "Breached Core Chassis",
        penalty: "-3 Grit, -2 Nerve",
        isLimb: false,
    },
];

function hasPartCondition(conditions: readonly string[], part: BotPartSpec): boolean {
    for (const c of conditions) {
        if (c === part.id || c === part.localId || c.endsWith(":" + part.localId) || c === part.label) {
            return true;
        }
    }
    return false;
}

function activePartsOf(
    member: CharacterHandle,
    added?: BotPartSpec,
    cleared?: readonly BotPartSpec[]
): BotPartSpec[] {
    const out: BotPartSpec[] = [];
    const conditions = member.has("vitals") ? member.vitals.conditions : [];
    for (const part of BOT_PARTS) {
        if (cleared && cleared.indexOf(part) >= 0) continue;
        if (hasPartCondition(conditions, part) || (added && added.id === part.id)) {
            out.push(part);
        }
    }
    return out;
}

function readTrack(
    tracks: Readonly<Record<string, CharacterGauge>>,
    qualified: string,
    shortKey: string
): { current: number; max: number } {
    return tracks[qualified] ?? tracks[shortKey] ?? { current: 0, max: 0 };
}

function readDerivedNum(
    derived: Readonly<Record<string, number | boolean | string>>,
    qualified: string,
    shortKey: string
): number {
    const v = derived[qualified] ?? derived[shortKey];
    return typeof v === "number" ? v : 0;
}

project("hud_vitals", { reads: ["hotbar"] }, (_state, reads) => {
    const members = party().members;
    const idx = Math.max(0, (reads.hotbar?.active_member ?? 1) - 1);
    const lead = members[idx] ?? members[0];
    const tracks = lead && lead.has("vitals") ? lead.vitals.tracks : {};
    return {
        hp: readTrack(tracks, "doom-rules:hp", "hp").current,
        armor: readTrack(tracks, "doom-rules:armor", "armor").current,
        bullets: readTrack(tracks, "doom-rules:ammo_bullets", "ammo_bullets").current,
        shells: readTrack(tracks, "doom-rules:ammo_shells", "ammo_shells").current,
    };
});

function countPackItem(pack: PackSlice, qualifiedId: string, localId: string): number {
    let count = 0;
    for (const it of pack.items) {
        if (it.id === qualifiedId || it.local_id === localId) {
            count++;
        }
    }
    return count;
}

function computeChassisSnapshot(
    pendingAdd?: { readonly name: string; readonly part: BotPartSpec },
    pendingClear?: { readonly name: string; readonly parts: readonly BotPartSpec[] }
): { readonly intact: number; readonly total: number; readonly summary: string } {
    const members = party().members;
    const total = members.length;
    let intact = 0;
    const segments: string[] = [];

    for (const m of members) {
        const addPart = pendingAdd && pendingAdd.name === m.name ? pendingAdd.part : undefined;
        const clearParts = pendingClear && pendingClear.name === m.name ? pendingClear.parts : undefined;
        const damaged = activePartsOf(m, addPart, clearParts);

        if (m.vitals.down) {
            segments.push(`${m.name}: DOWN${damaged.length > 0 ? "[" + damaged.map(p => p.shortTag).join(",") + "]" : ""}`);
        } else if (damaged.length === 0) {
            intact++;
            segments.push(`${m.name}: OK`);
        } else {
            segments.push(`${m.name}: DMG[${damaged.map(p => p.shortTag).join(",")}]`);
        }
    }

    const summary = `CHASSIS ${intact}/${total} INTACT — ${segments.join(" | ")}`;
    return { intact, total, summary };
}

function refreshStatus(
    procgenSector: number,
    kills: number,
    totalEnemies: number,
    items: number,
    secrets: number,
    totalSecrets: number,
    armorTier: string,
    completed: boolean,
    pendingAdd?: { readonly name: string; readonly part: BotPartSpec },
    pendingClear?: { readonly name: string; readonly parts: readonly BotPartSpec[] }
): void {
    const snap = computeChassisSnapshot(pendingAdd, pendingClear);
    set("chassis_summary", snap.summary);

    if (procgenSector >= 1) {
        set(
            "status_line",
            `MARS SECTOR ${procgenSector} — KILLS ${kills} | LOOT ${items} | SECRETS ${secrets} | CHASSIS ${snap.intact}/${snap.total} INTACT`
        );
        return;
    }
    const tag = completed ? "E1M1: HANGAR [CLEARED]" : "E1M1: HANGAR";
    set(
        "status_line",
        `${tag} — KILLS ${kills}/${totalEnemies} | ITEMS ${items} | SECRETS ${secrets}/${totalSecrets} | CHASSIS ${snap.intact}/${snap.total} | ARMOR: ${armorTier.toUpperCase()}`
    );
}

function resolveBodyPos(bodyId: string): Point3D | null {
    const tac = tactics();
    if (!tac) return null;
    for (const b of tac.bodies) {
        if (b.id === bodyId && b.pos) {
            return b.pos;
        }
    }
    return tac.party_pos;
}

function resolveBotPos(botName: string): Point3D | null {
    const tac = tactics();
    if (!tac) return null;
    for (const b of tac.bodies) {
        if (b.name === botName && b.pos) {
            return b.pos;
        }
    }
    return tac.party_pos;
}

function spawnSparkBurstAt(pos: Point3D | null): void {
    if (!pos) return;
    op({
        op: "spawn_fx",
        fx: "tales-rust:fx_bot_sparks_hit",
        pos: { x: pos.x, y: pos.y, z: pos.z + 0.9 },
        duration: 0.7,
    });
}

// ---------------------------------------------------------------------------
// Deterministic Player / Console Commands
// ---------------------------------------------------------------------------

command("tallies", (_words, state) => {
    const snap = computeChassisSnapshot();
    if (state.procgen_sector >= 1) {
        say(
            `Mars Sector ${state.procgen_sector} — Kills: ${state.kills} | Loot Pickups: ${state.items_collected} | Secrets: ${state.secrets_found} | Barrels: ${state.barrels_exploded} | Cover Shredded: ${state.props_shattered} | Parts Damaged: ${state.parts_damaged_total} | Repaired: ${state.parts_repaired_total} | ${snap.summary}`
        );
        return;
    }
    const kPct = state.total_enemies > 0 ? Math.floor((state.kills * 100) / state.total_enemies) : 100;
    const sPct = state.total_secrets > 0 ? Math.floor((state.secrets_found * 100) / state.total_secrets) : 100;
    say(
        `E1M1: Hangar — Kills: ${state.kills}/${state.total_enemies} (${kPct}%) | Items: ${state.items_collected} | Secrets: ${state.secrets_found}/${state.total_secrets} (${sPct}%) | Barrels: ${state.barrels_exploded} | Cover Shredded: ${state.props_shattered} | Parts Damaged: ${state.parts_damaged_total} | Repaired: ${state.parts_repaired_total} | ${snap.summary}`
    );
});

command(
    "chassis",
    (_words, state) => {
        const members = party().members;
        const pack = slice("pack");
        const fullKits = countPackItem(pack, "tales-rust:field_repair_kit", "field_repair_kit");
        const splints = countPackItem(pack, "tales-rust:servo_patch_kit", "servo_patch_kit");
        const juryReady = state.jury_rig_used_sector !== state.procgen_sector;

        const lines: string[] = [];
        let intactCount = 0;
        members.forEach((m, index) => {
            const hp = readTrack(m.vitals.tracks, "doom-rules:hp", "hp");
            const armor = readTrack(m.vitals.tracks, "doom-rules:armor", "armor");
            const damaged = activePartsOf(m);
            if (!m.vitals.down && damaged.length === 0) intactCount++;

            const dmgList = damaged.map(p => `${p.label} (${p.penalty})`).join("; ");
            const statusStr = m.vitals.down
                ? damaged.length > 0
                    ? `OFFLINE/DOWN — ${dmgList}`
                    : "OFFLINE/DOWN"
                : damaged.length === 0
                  ? "INTACT"
                  : dmgList;
            lines.push(`  [${index + 1}] ${m.name} (${hp.current}/${hp.max} HP, ${armor.current} ARM): ${statusStr}`);
        });

        say(
            `=== SQUAD CHASSIS DIAGNOSTICS (${intactCount}/${members.length} INTACT) ===\n` +
                lines.join("\n") +
                `\nSupplies: ${fullKits}x UAC Chassis Repair Kit | ${splints}x Emergency Servo Splint | Reyes-04 Field Jury-Rig: ${juryReady ? "READY" : "USED THIS SECTOR"} (run 'fieldrepair [1-4]')`
        );
    },
    {
        costs_time: false,
        usage: "chassis",
        description: "Inspect 4-bot modular chassis status, damaged parts, stat penalties, and available repair supplies.",
    }
);

command(
    "fieldrepair",
    (words, state) => {
        const members = party().members;
        if (members.length === 0) {
            return "No active squad bots to repair.";
        }

        // Resolve target bot (explicit 1-4 / name, or auto-select most damaged).
        let target: CharacterHandle | undefined;
        const argRaw = words[1];
        if (argRaw !== undefined) {
            const arg = argRaw.trim().toLowerCase();
            const parsed = Number(arg);
            if (!isNaN(parsed) && parsed >= 1 && parsed <= members.length) {
                target = members[Math.floor(parsed) - 1];
            } else {
                for (const m of members) {
                    if (m.name.toLowerCase().startsWith(arg)) {
                        target = m;
                        break;
                    }
                }
            }
            if (!target) {
                return `Unknown squad bot '${argRaw}'. Use 1-${members.length} or a bot callsign (Vance-01, Kowalski-02, Chen-03, Reyes-04).`;
            }
        } else {
            let bestScore = -1;
            for (const m of members) {
                const damaged = activePartsOf(m);
                const hp = readTrack(m.vitals.tracks, "doom-rules:hp", "hp");
                const armor = readTrack(m.vitals.tracks, "doom-rules:armor", "armor");
                const missingHp = Math.max(0, hp.max - hp.current);
                const missingArmor = Math.max(0, 60 - armor.current);
                const score = damaged.length * 1000 + missingHp * 3 + missingArmor;
                if (score > bestScore && (damaged.length > 0 || missingHp > 0 || missingArmor > 0)) {
                    bestScore = score;
                    target = m;
                }
            }
            if (!target) {
                return "All 4 squad bots have intact chassis and full service plating — no field repair needed.";
            }
        }

        const damaged = activePartsOf(target);
        const hp = readTrack(target.vitals.tracks, "doom-rules:hp", "hp");
        const armor = readTrack(target.vitals.tracks, "doom-rules:armor", "armor");
        if (damaged.length === 0 && hp.current >= hp.max && armor.current >= 60) {
            return `${target.name}'s chassis is already 100% intact (${hp.current}/${hp.max} HP, ${armor.current} ARM).`;
        }

        const pack = slice("pack");
        const fullKits = countPackItem(pack, "tales-rust:field_repair_kit", "field_repair_kit");
        const splints = countPackItem(pack, "tales-rust:servo_patch_kit", "servo_patch_kit");
        const hasCoreOrOptics = damaged.some(p => !p.isLimb);
        const hasLimbDamage = damaged.some(p => p.isLimb);
        const targetPos = resolveBotPos(target.name);

        // 1) Prefer Emergency Servo Splint when only limbs are damaged (or when out of full kits & limbs/HP need patching).
        const useSplint =
            splints > 0 &&
            ((!hasCoreOrOptics && hasLimbDamage) || (fullKits === 0 && (hasLimbDamage || damaged.length === 0)));

        if (useSplint) {
            const cleared = BOT_PARTS.filter(p => p.isLimb);
            op({
                op: "apply",
                creature: target.id,
                operations: [
                    { op: "take_item", item: "tales-rust:servo_patch_kit", count: "1" },
                    { op: "remove_condition", condition: "tales-rust:part_right_arm_blown" },
                    { op: "remove_condition", condition: "tales-rust:part_left_arm_blown" },
                    { op: "remove_condition", condition: "tales-rust:part_leg_actuator_damaged" },
                    { op: "heal", track: "doom-rules:hp", amount: "15" },
                    { op: "heal", track: "doom-rules:armor", amount: "10" },
                ],
            });
            if (targetPos) {
                op({ op: "spawn_fx", fx: "tales-rust:fx_gadget_field_pulse", pos: { x: targetPos.x, y: targetPos.y, z: targetPos.z + 0.85 }, duration: 0.9 });
            }
            const fixedCount = damaged.filter(p => p.isLimb).length;
            set("parts_repaired_total", state.parts_repaired_total + fixedCount);
            refreshStatus(
                state.procgen_sector,
                state.kills,
                state.total_enemies,
                state.items_collected,
                state.secrets_found,
                state.total_secrets,
                state.armor_tier,
                state.e1m1_completed,
                undefined,
                { name: target.name, parts: cleared }
            );
            say(
                `[FIELD REPAIR] Applied Emergency Servo Splint to ${target.name} — restored ${fixedCount > 0 ? fixedCount + " damaged limb actuator(s)" : "servo frame"} (+15 HP, +10 Armor).`
            );
            return undefined;
        }

        // 2) Full UAC Chassis Repair Kit — clears all 5 localized part conditions + restores +35 HP / +25 Armor.
        if (fullKits > 0) {
            op({
                op: "apply",
                creature: target.id,
                operations: [
                    { op: "take_item", item: "tales-rust:field_repair_kit", count: "1" },
                    { op: "remove_condition", condition: "tales-rust:part_optics_cracked" },
                    { op: "remove_condition", condition: "tales-rust:part_right_arm_blown" },
                    { op: "remove_condition", condition: "tales-rust:part_left_arm_blown" },
                    { op: "remove_condition", condition: "tales-rust:part_leg_actuator_damaged" },
                    { op: "remove_condition", condition: "tales-rust:part_chassis_breached" },
                    { op: "heal", track: "doom-rules:hp", amount: "35" },
                    { op: "heal", track: "doom-rules:armor", amount: "25" },
                ],
            });
            if (targetPos) {
                op({ op: "spawn_fx", fx: "tales-rust:fx_gadget_field_pulse", pos: { x: targetPos.x, y: targetPos.y, z: targetPos.z + 0.85 }, duration: 0.95 });
            }
            set("parts_repaired_total", state.parts_repaired_total + damaged.length);
            refreshStatus(
                state.procgen_sector,
                state.kills,
                state.total_enemies,
                state.items_collected,
                state.secrets_found,
                state.total_secrets,
                state.armor_tier,
                state.e1m1_completed,
                undefined,
                { name: target.name, parts: BOT_PARTS }
            );
            say(
                `[FIELD REPAIR] Welded UAC Chassis Repair Kit onto ${target.name} — ${damaged.length > 0 ? "all " + damaged.length + " damaged module(s) restored" : "frame reinforcement complete"} (+35 HP, +25 Armor).`
            );
            return undefined;
        }

        // 3) Emergency Fallback — Reyes-04 Field Jury-Rig (1/sector, 1d20 + tech_mod + 2 vs DC 12).
        const reyes = members.find(m => m.name.startsWith("Reyes") && !m.vitals.down && !m.vitals.dead);
        if (!reyes) {
            return "No repair kits in squad pack, and Tech Bot Reyes-04 is offline for a Field Jury-Rig.";
        }
        if (state.jury_rig_used_sector === state.procgen_sector) {
            return "No repair kits left and Reyes-04 already used Field Jury-Rig in this sector — locate a UAC Field Terminal or supply locker.";
        }

        set("jury_rig_used_sector", state.procgen_sector);
        const techMod = readDerivedNum(reyes.stats.derived, "doom-rules:tech_mod", "tech_mod");
        const d20 = roll(20);
        const total = d20 + techMod + 2;

        if (total >= 12) {
            const firstPart = damaged[0];
            const ops: InlineOp[] = [{ op: "heal", track: "doom-rules:hp", amount: "15" }];
            if (firstPart) {
                ops.unshift({ op: "remove_condition", condition: firstPart.id });
            }
            op({ op: "apply", creature: target.id, operations: ops });
            if (targetPos) {
                op({ op: "spawn_fx", fx: "tales-rust:fx_gadget_field_pulse", pos: { x: targetPos.x, y: targetPos.y, z: targetPos.z + 0.85 }, duration: 0.9 });
            }
            set("parts_repaired_total", state.parts_repaired_total + (firstPart ? 1 : 0));
            refreshStatus(
                state.procgen_sector,
                state.kills,
                state.total_enemies,
                state.items_collected,
                state.secrets_found,
                state.total_secrets,
                state.armor_tier,
                state.e1m1_completed,
                undefined,
                firstPart ? { name: target.name, parts: [firstPart] } : undefined
            );
            say(
                `[JURY-RIG SUCCESS] Reyes-04 rolled ${d20}+${techMod + 2}=${total} vs DC 12 — bypassed ${target.name}'s ${firstPart ? firstPart.label : "power bus"} (+15 HP).`
            );
            return undefined;
        }

        op({
            op: "apply",
            creature: target.id,
            operations: [{ op: "heal", track: "doom-rules:hp", amount: "5" }],
        });
        say(
            `[JURY-RIG PARTIAL] Reyes-04 rolled ${d20}+${techMod + 2}=${total} vs DC 12 — arcing harness resisted full bypass (+5 HP emergency patch only; find a UAC Terminal or Repair Kit).`
        );
        return undefined;
    },
    {
        usage: "fieldrepair [1-4|name]",
        description: "Field-repair damaged bot chassis parts using a UAC Chassis Repair Kit, Emergency Servo Splint, or Reyes's Field Jury-Rig.",
    }
);

// ---------------------------------------------------------------------------
// Tactical Combat Hooks — Modular Part Damage & Diet-Brutal Kill Rupture FX
// ---------------------------------------------------------------------------

function isZombieBotMonster(monsterId: string): boolean {
    return (
        monsterId.endsWith(":zbot_rifleman") ||
        monsterId.endsWith(":zbot_breacher") ||
        monsterId === "zbot_rifleman" ||
        monsterId === "zbot_breacher"
    );
}

function isPropFaction(faction: string): boolean {
    return faction === "cover" || faction === "hazards";
}

// Keep Hell-Bugs and Squad Companions focused on real combatants (never aggroing onto cover/crates/barrels),
// while the player ('party') can freely shoot, kick, and shred any cover prop or explosive barrel.
hook("tactics.behavior_guard", (q) => {
    if (!q.by_data) return undefined;
    if (q.to === "engage" || q.to === "fireball" || q.to === "pursue" || q.to === "rush" || q.to === "fight" || q.to === "support") {
        const hasRealFoe = q.foes.some(f => !isPropFaction(f.faction));
        if (!hasRealFoe) return false;
    }
    return undefined;
});

hook("tactics.select_target", (q) => {
    if (q.body === "party") return undefined;
    const real = q.candidates.filter(c => !isPropFaction(c.faction));
    if (real.length === 0) return null;
    if (real.some(c => c.body === q.by_data)) return undefined;
    return real[0]?.body ?? null;
});

// Incremental 12.5 cm sub-voxel wall & pillar carving (#11964) whenever gunfire, melee, or blasts
// strike world geometry — floors and outer perimeter walls remain 100% protected.
on("tactics.world_hit", (ev, _state) => {
    if (ev.reason !== "wall" || !ev.pos) return;
    const act = `${ev.action}`.toLowerCase();
    // Radii in authored voxels of 12.5 cm, whatever the detail, and large on purpose: a fight wrecks the place.
    // Across, a bullet's hole is 37 cm, a shotgun's one metre and a blast's two.
    let radius = 1.5;
    if (act.includes("frag") || act.includes("barrel") || act.includes("blast")) {
        radius = 8;
    } else if (act.includes("shotgun") || act.includes("sawed_off") || act.includes("magnum")) {
        radius = 4;
    }
    op({
        op: "carve_voxels",
        pos: { x: ev.pos.x, y: ev.pos.y, z: ev.pos.z },
        radius_voxels: radius,
        min_z_voxel: 0,
        preserve_floor: true,
        preserve_perimeter: true,
        scorch_surface: "scorch_crater",
        scorch_share: 0.17,
    });
    // Every hit answers: chips and sparks for a bullet, a burst of rubble and dust for more.
    const heavy = radius > 2;
    op({
        op: "spawn_fx",
        fx: heavy ? "tales-rust:fx_cover_shatter_heavy" : "tales-rust:fx_cover_chip_debris",
        pos: { x: ev.pos.x, y: ev.pos.y, z: Math.max(0, ev.pos.z - (heavy ? 0.65 : 0.45)) },
        duration: heavy ? 1.1 : 0.6,
        decal_duration: 0,
    });
});

on("tactics.member_damaged", (ev, state) => {
    if (ev.damage <= 0) return;

    // Material-aware hit FX: dual sparks + acid spores on Infested Zombie-Bots,
    // and acid-green ichor & chitin on Hell-Bugs.
    if (!ev.party) {
        const monsterId = `${ev.definition}`;
        const hitPos = resolveBodyPos(ev.body);
        if (hitPos) {
            if (isZombieBotMonster(monsterId)) {
                op({
                    op: "spawn_fx",
                    fx: "tales-rust:fx_bot_sparks_hit",
                    pos: { x: hitPos.x, y: hitPos.y, z: hitPos.z + 0.85 },
                    duration: 0.65,
                });
                op({
                    op: "spawn_fx",
                    fx: "tales-rust:fx_bug_ichor_burst",
                    pos: { x: hitPos.x, y: hitPos.y, z: hitPos.z + 0.65 },
                    duration: 0.65,
                    decal_duration: 0,
                });
            } else if (!monsterId.endsWith(":explosive_barrel") && monsterId !== "explosive_barrel") {
                const heavy = ev.damage >= 9;
                op({
                    op: "spawn_fx",
                    fx: heavy ? "tales-rust:fx_bug_ichor_heavy" : "tales-rust:fx_bug_ichor_burst",
                    pos: { x: hitPos.x, y: hitPos.y, z: hitPos.z + 0.6 },
                    duration: heavy ? 0.85 : 0.65,
                    decal_duration: 0,
                });
            }
        }
        return;
    }

    const members = party().members;
    const botIndex = members.findIndex(m => m.id === ev.member);
    const bot = botIndex >= 0 ? members[botIndex] : undefined;
    if (!bot) return;

    const already = activePartsOf(bot);
    const undamaged = BOT_PARTS.filter(p => already.indexOf(p) < 0);
    if (undamaged.length === 0) return;

    const hp = readTrack(bot.vitals.tracks, "doom-rules:hp", "hp");
    const armor = readTrack(bot.vitals.tracks, "doom-rules:armor", "armor");
    const lowHp = hp.max > 0 && hp.current <= hp.max * 0.55;
    const heavyHit = ev.damage >= 10 || (armor.current <= 20 && ev.damage >= 7) || (lowHp && ev.damage >= 6);
    if (!heavyHit) return;

    const gritMod = readDerivedNum(bot.stats.derived, "doom-rules:grit_mod", "grit_mod");
    const dc = 10 + (ev.damage >= 18 ? 5 : ev.damage >= 13 ? 3 : 1) + (armor.current <= 10 ? 2 : 0);
    const save = roll(20) + gritMod;
    if (save >= dc) return;

    const chosen = undamaged[roll(undamaged.length) - 1];
    if (!chosen) return;

    op({
        op: "apply",
        creature: bot.id,
        operations: [{ op: "apply_condition", condition: chosen.id }],
    });
    spawnSparkBurstAt(resolveBodyPos(ev.body));

    set("parts_damaged_total", state.parts_damaged_total + 1);
    refreshStatus(
        state.procgen_sector,
        state.kills,
        state.total_enemies,
        state.items_collected,
        state.secrets_found,
        state.total_secrets,
        state.armor_tier,
        state.e1m1_completed,
        { name: bot.name, part: chosen }
    );
    say(
        `[CHASSIS DAMAGE] ${bot.name} failed integrity save (${save} vs DC ${dc}) — ${chosen.label} (${chosen.penalty})! Use a Repair Kit or 'fieldrepair ${botIndex + 1}'.`
    );
});

on("tactics.member_down", (ev, state) => {
    if (!ev.party) return;

    const members = party().members;
    const bot = members.find(m => m.id === ev.member);
    if (!bot) return;

    const already = activePartsOf(bot);
    const undamaged = BOT_PARTS.filter(p => already.indexOf(p) < 0);
    if (already.length >= 2 || undamaged.length === 0) {
        refreshStatus(
            state.procgen_sector,
            state.kills,
            state.total_enemies,
            state.items_collected,
            state.secrets_found,
            state.total_secrets,
            state.armor_tier,
            state.e1m1_completed
        );
        return;
    }

    const chosen = undamaged[roll(undamaged.length) - 1];
    if (!chosen) return;

    op({
        op: "apply",
        creature: bot.id,
        operations: [{ op: "apply_condition", condition: chosen.id }],
    });
    spawnSparkBurstAt(resolveBodyPos(ev.body));

    set("parts_damaged_total", state.parts_damaged_total + 1);
    refreshStatus(
        state.procgen_sector,
        state.kills,
        state.total_enemies,
        state.items_collected,
        state.secrets_found,
        state.total_secrets,
        state.armor_tier,
        state.e1m1_completed,
        { name: bot.name, part: chosen }
    );
    say(
        `[CRITICAL CHASSIS BREACH] ${bot.name} went offline with ${chosen.label} (${chosen.penalty})!`
    );
});

on("tactics.body_defeated", (ev, state) => {
    const pos = ev.pos;
    if (!pos) return;

    const isZBot = ev.definitions.some(m => isZombieBotMonster(`${m}`));
    if (isZBot) {
        op({
            op: "spawn_fx",
            fx: "tales-rust:fx_bot_sparks_hit",
            pos: { x: pos.x, y: pos.y, z: pos.z + 0.85 },
            duration: 0.85,
        });
        op({
            op: "spawn_fx",
            fx: "tales-rust:fx_bug_kill_rupture",
            pos: { x: pos.x, y: pos.y, z: pos.z + 0.65 },
            duration: 1.0,
            decal_duration: 0,
        });
        return;
    }

    if (ev.faction === "demons") {
        op({
            op: "spawn_fx",
            fx: "tales-rust:fx_bug_kill_rupture",
            pos: { x: pos.x, y: pos.y, z: pos.z + 0.65 },
            duration: 1.0,
            decal_duration: 0,
        });
        return;
    }

    const isBarrel =
        ev.faction === "hazards" ||
        ev.definitions.some(m => m === "doom-rules:explosive_barrel" || m.endsWith(":explosive_barrel"));
    if (isBarrel) {
        op({
            op: "spawn_fx",
            fx: "tales-rust:fx_frag_explosion",
            pos: { x: pos.x, y: pos.y, z: pos.z + 0.55 },
            duration: 1.25,
            decal_duration: 0,
        });
        op({
            op: "carve_voxels",
            pos: { x: pos.x, y: pos.y, z: pos.z + 0.85 },
            radius_voxels: 8,
            min_z_voxel: 0,
            preserve_floor: true,
            preserve_perimeter: true,
            scorch_surface: "scorch_crater",
            scorch_share: 0.17,
        });
    }
});

// Keep HUD chassis summary synced whenever the player uses a repair kit directly via `use <member> field_repair_kit` or changes areas.
on("turn.after", (ev, state) => {
    if (ev.verb === "use" || ev.verb === "rest") {
        refreshStatus(
            state.procgen_sector,
            state.kills,
            state.total_enemies,
            state.items_collected,
            state.secrets_found,
            state.total_secrets,
            state.armor_tier,
            state.e1m1_completed
        );
    }
});

// ---------------------------------------------------------------------------
// First-person stances: how the leader's arms carry the weapon in hand
// ---------------------------------------------------------------------------

// Weapons whose idle, walk, kick and throw have clips of their own (fps_idle_<stance> and so on in the bots' arms
// sheets, assets.json). Blades use the plain fps_idle, fps_walk, fps_quick_kick and fps_throw_frag.
const STANCES: Readonly<Record<string, string>> = {
    weapon_pistol: "pistol",
    weapon_magnum: "pistol",
    weapon_shotgun: "shotgun",
    weapon_combat_shotgun: "shotgun",
    weapon_sawed_off: "shotgun",
    weapon_carbine: "carbine",
    weapon_smg: "smg",
    weapon_fist: "fist",
};
const STANCE_CLIPS = ["fps_idle", "fps_walk", "fps_quick_kick", "fps_throw_frag"] as const;
// Gadgets are used without a move of their own: the weapon stays in its idle.
const GADGET_CLIPS = ["fps_use_med_injector", "fps_use_shield_cell", "fps_use_stim_booster"] as const;
// The areas' hotbar_slots, in order.
const WEAPON_SLOTS = ["main_gun", "sidearm", "melee"] as const;
const SLOT_KEYS = "123";
const WEAPON_VERBS = ["hotbar", "equip", "unequip", "wear", "wield", "inv", "inventory", "drop", "give", "pack", "ui-drop"];

// ready_slots holds one digit for each member: the WEAPON_SLOTS number they last readied. As in the game itself, a slot
// that has been emptied falls back to the first one with a weapon in it.
function readyWeapons(slots: string): void {
    party().members.forEach((member, index) => {
        const worn = (slot: string | undefined) =>
            member.belongings.equipment.find(item => item.slot !== null && item.slot.split(":").pop() === slot);
        const chosen = WEAPON_SLOTS[SLOT_KEYS.indexOf(slots.charAt(index) || "1")];
        const weapon = worn(chosen) ?? WEAPON_SLOTS.map(worn).find(item => item !== undefined);
        const stance = weapon ? STANCES[weapon.local_id] : undefined;
        op({
            op: "set_figure_clips",
            target: `character:${member.id}`,
            ...(stance
                ? {
                    clips: {
                        ...Object.fromEntries(STANCE_CLIPS.map(clip => [clip, `${clip}_${stance}`])),
                        ...Object.fromEntries(GADGET_CLIPS.map(clip => [clip, `fps_idle_${stance}`])),
                    },
                }
                : { clear: [...STANCE_CLIPS, ...GADGET_CLIPS] }),
        });
    });
}

on("exploration.pass", (ev, state) => {
    if (ev.refused || !WEAPON_VERBS.includes(ev.verb)) return;
    let slots = state.ready_slots.padEnd(party().members.length, "1");
    const key = ev.command.trim().split(" ").pop() ?? "";
    if (ev.verb === "hotbar" && key.length === 1 && SLOT_KEYS.includes(key)) {
        const leader = slice("hotbar").active_member - 1;
        slots = slots.slice(0, leader) + key + slots.slice(leader + 1);
        set("ready_slots", slots);
    }
    readyWeapons(slots);
});

on("area.entered", (_ev, state) => {
    readyWeapons(state.ready_slots);
    refreshStatus(
        state.procgen_sector,
        state.kills,
        state.total_enemies,
        state.items_collected,
        state.secrets_found,
        state.total_secrets,
        state.armor_tier,
        state.e1m1_completed
    );
});

// ---------------------------------------------------------------------------
// Campaign Event Tracking (Sectors, Kills, Loot, Secrets, Terminal Repair)
// ---------------------------------------------------------------------------

const HAND_REACH_CELLS = 3;

/** Puts another piece on the wall where one of these hangs within the party's reach. */
function showBeside(feature: string, piece: string): void {
    const party = tactics()?.party_at;
    if (!party) {
        return;
    }

    const away = (hung: VoxelPieceInfo): number => Math.abs(hung.x - party.x) + Math.abs(hung.y - party.y);
    const nearest = voxel_pieces().filter((hung) => hung.id.startsWith(feature) && away(hung) <= HAND_REACH_CELLS).sort((a, b) => away(a) - away(b))[0];
    if (nearest) {
        op({ op: "set_voxel_piece", id: nearest.id, piece });
    }
}

on("campaign.event", (ev, state) => {
    // A crate or a piece of cover broke: the on_break events of the sectors' voxel props.
    if (ev.event === "tales-rust:on_crate_smashed" || ev.event === "tales-rust:on_cover_shattered") {
        set("props_shattered", state.props_shattered + 1);
    }

    const id: string = `${ev.event}`;

    // What the party has its hands on shows that it was used.
    if (id.endsWith(":use_security_relay")) {
        showBeside("security_relay", "relay_on");
    } else if (id.endsWith(":use_uac_terminal")) {
        showBeside("uac_terminal", "console_read");
    }

    // The keypads by the locked doors show that the card, or the last relay, opens them.
    if (id.endsWith(":pickup_blue_keycard") || id.endsWith(":relay_unlock_clearance")) {
        voxel_pieces().filter((piece) => piece.id.startsWith("door_keypad")).forEach((piece) => op({ op: "set_voxel_piece", id: piece.id, piece: "keypad_open" }));
    }

    if (id.endsWith(":deploy_sector_1") || id === "deploy_sector_1") {
        set("procgen_sector", 1);
        refreshStatus(1, state.kills, state.total_enemies, state.items_collected, state.secrets_found, state.total_secrets, state.armor_tier, false);
        return;
    }
    if (id.endsWith(":deploy_sector_2") || id === "deploy_sector_2") {
        set("procgen_sector", 2);
        refreshStatus(2, state.kills, state.total_enemies, state.items_collected, state.secrets_found, state.total_secrets, state.armor_tier, false);
        return;
    }
    if (id.endsWith(":deploy_sector_3") || id === "deploy_sector_3") {
        set("procgen_sector", 3);
        refreshStatus(3, state.kills, state.total_enemies, state.items_collected, state.secrets_found, state.total_secrets, state.armor_tier, false);
        return;
    }

    if (id.endsWith(":terminal_repair_ok") || id === "terminal_repair_ok") {
        const tacPos = tactics()?.party_pos ?? null;
        if (tacPos) {
            op({ op: "spawn_fx", fx: "tales-rust:fx_gadget_field_pulse", pos: { x: tacPos.x, y: tacPos.y, z: tacPos.z + 0.6 }, duration: 1.0 });
        }
        refreshStatus(state.procgen_sector, state.kills, state.total_enemies, state.items_collected, state.secrets_found, state.total_secrets, state.armor_tier, state.e1m1_completed);
        return;
    }

    if (id.endsWith(":on_enemy_defeated") || id === "on_enemy_defeated") {
        const next = state.kills + 1;
        set("kills", next);
        refreshStatus(state.procgen_sector, next, state.total_enemies, state.items_collected, state.secrets_found, state.total_secrets, state.armor_tier, state.e1m1_completed);
        return;
    }

    if (id.endsWith(":on_barrel_exploded") || id === "on_barrel_exploded") {
        set("barrels_exploded", state.barrels_exploded + 1);
        return;
    }

    if (id.endsWith(":discover_sector_secret") || id === "discover_sector_secret") {
        const next = state.secrets_found + 1;
        set("secrets_found", next);
        refreshStatus(state.procgen_sector, state.kills, state.total_enemies, state.items_collected, next, state.total_secrets, state.armor_tier, state.e1m1_completed);
        return;
    }

    if (id.endsWith(":secret_1_found") || id === "secret_1_found") {
        if (!state.secret_1) {
            const next = state.secrets_found + 1;
            set("secret_1", true);
            set("secrets_found", next);
            refreshStatus(state.procgen_sector, state.kills, state.total_enemies, state.items_collected, next, state.total_secrets, state.armor_tier, state.e1m1_completed);
        }
        return;
    }

    if (id.endsWith(":secret_2_found") || id === "secret_2_found") {
        if (!state.secret_2) {
            const next = state.secrets_found + 1;
            set("secret_2", true);
            set("secrets_found", next);
            refreshStatus(state.procgen_sector, state.kills, state.total_enemies, state.items_collected, next, state.total_secrets, state.armor_tier, state.e1m1_completed);
        }
        return;
    }

    if (id.endsWith(":secret_3_found") || id === "secret_3_found") {
        if (!state.secret_3) {
            const next = state.secrets_found + 1;
            set("secret_3", true);
            set("secrets_found", next);
            refreshStatus(state.procgen_sector, state.kills, state.total_enemies, state.items_collected, next, state.total_secrets, state.armor_tier, state.e1m1_completed);
        }
        return;
    }

    if (id.includes("pickup_") && !id.endsWith("_fx") && !id.endsWith("_give") && !id.endsWith("_shells") && !id.endsWith("_msg") && !id.endsWith("_xp")) {
        const nextItems = state.items_collected + 1;
        set("items_collected", nextItems);
        let tier = state.armor_tier;
        if (id.endsWith("pickup_green_armor")) tier = "green (33%)";
        else if (id.endsWith("pickup_blue_armor")) tier = "blue (50%)";
        else if (id.endsWith("pickup_rad_suit")) tier = "hazmat (nukage-proof)";
        else if (id.endsWith("pickup_armor_bonus") && tier === "none") tier = "green (33%)";
        set("armor_tier", tier);
        refreshStatus(state.procgen_sector, state.kills, state.total_enemies, nextItems, state.secrets_found, state.total_secrets, tier, state.e1m1_completed);
        return;
    }

    if (id.endsWith(":exit_e1m1") || id === "exit_e1m1") {
        set("e1m1_completed", true);
        refreshStatus(0, state.kills, state.total_enemies, state.items_collected, state.secrets_found, state.total_secrets, state.armor_tier, true);
        const kPct = state.total_enemies > 0 ? Math.floor((state.kills * 100) / state.total_enemies) : 100;
        const sPct = state.total_secrets > 0 ? Math.floor((state.secrets_found * 100) / state.total_secrets) : 100;
        say(`=== E1M1: HANGAR FINISHED === Kills ${kPct}% (${state.kills}/${state.total_enemies}) | Items ${state.items_collected} | Secrets ${sPct}% (${state.secrets_found}/${state.total_secrets})`);
    }
});
