// Tales of Rust — Preconfigured FPS Animation Studio Plugin for Asset Studio Hub.
//
// Demonstrates Asset Studio's prefab `ctx.mountMotionWorkspace(container, config)` helper:
// dynamically reads bots, weapons and `fps_offset` directly from `modules/tales-rust/assets.json`, takes each weapon's
// hold and size from its weapon-rig (kept in step with attachments.json by tools/parabot-paint/rebake_fps_clip.py), wires up `modules/tales-rust/source/motion/fps/*.motion.json`,
// and drops straight into the pre-configured Motion / FPS Studio jam bar with zero editor boilerplate.
//
// (Note: for static lists with zero JS, you can also omit `uiModule` and just use
// `"preset": "motion-fps"` + `"config": { characters, weapons, animations, camera }` in asset-studio.json.)

const MODULE_ROOT = 'modules/tales-rust';

function prettyLabel(id) {
  return String(id || '')
    .replace(/^bot_/, '')
    .replace(/^weapon_/, '')
    .replace(/_model$/, '')
    .split('_')
    .map((w) => (w ? w[0].toUpperCase() + w.slice(1) : ''))
    .join(' ');
}

function defaultAnimForWeapon(id) {
  const k = String(id || '').toLowerCase();
  if (k.includes('shotgun')) return 'FPS_Shotgun_Fire';
  if (k.includes('smg')) return 'FPS_SMG_Fire';
  if (k.includes('fist')) return 'FPS_Punch';
  if (k.includes('pistol')) return 'FPS_Pistol_Fire';
  if (k.includes('bayonet') || k.includes('crowbar')) return 'FPS_Melee_Slash';
  return 'FPS_Rifle_Fire';
}

function defaultRecipeForWeapon(id) {
  const k = String(id || '').toLowerCase();
  if (k.includes('shotgun')) return 'longarm';
  if (k.includes('pistol')) return 'pistol';
  if (k.includes('bayonet')) return 'dagger';
  if (k.includes('crowbar')) return 'sword';
  return 'rifle';
}

export async function mount(container, ctx) {
  const baseCfg = ctx.config || {};
  let characters = Array.isArray(baseCfg.characters) ? [...baseCfg.characters] : [];
  let weapons = Array.isArray(baseCfg.weapons) ? [...baseCfg.weapons] : [];

  try {
    const assetsUrl = `${ctx.apiBase}/plugin-assets/${encodeURIComponent(ctx.pluginId)}/${MODULE_ROOT}/assets.json`;
    const res = await fetch(assetsUrl);
    if (res.ok) {
      const assets = await res.json();
      if (Array.isArray(assets)) {
        const discoveredBots = [];
        const discoveredWeapons = [];

        for (const entry of assets) {
          if (!entry || entry.type !== 'asset' || !entry.file) continue;
          const tags = Array.isArray(entry.tags) ? entry.tags : [];

          // The game draws a bot's headless_model (its arms) in first person, with the bot's own fps_offset.
          if (tags.includes('first_person')) continue;
          if (tags.includes('bot') && entry.figure && entry.figure.kind === 'rigged_glb') {
            const arms = assets.find((a) => a && a.id === entry.figure.headless_model) || entry;
            const fpsOffset = Array.isArray(entry.figure.fps_offset) && entry.figure.fps_offset.length === 3
              ? entry.figure.fps_offset
              : [0, -0.4, -0.28];
            discoveredBots.push({
              id: entry.id,
              label: prettyLabel(entry.id),
              glb: `${MODULE_ROOT}/${arms.file}`,
              camera: {
                fovDeg: 90,
                eyeAnchorM: [0, 1.32, 0],
                fpsOffset,
              },
              default: entry.id.includes('vance'),
            });
          } else if (tags.includes('weapon') && /\.glb$/i.test(entry.file)) {
            const stem = String(entry.file).split('/').pop().replace(/\.glb$/i, '');
            discoveredWeapons.push({
              id: entry.id,
              label: prettyLabel(entry.id),
              glb: `${MODULE_ROOT}/${entry.file}`,
              weaponRig: `${MODULE_ROOT}/source/motion/rigs/${stem}.weapon-rig.json`,
              muzzleAxis: '+Z',
              recipe: defaultRecipeForWeapon(entry.id),
              defaultAnimation: defaultAnimForWeapon(entry.id),
              default: entry.id.includes('shotgun'),
            });
          }
        }

        if (discoveredBots.length > 0 && characters.length === 0) {
          characters = discoveredBots;
        }
        if (discoveredWeapons.length > 0 && weapons.length === 0) {
          weapons = discoveredWeapons;
        }
      }
    }
  } catch (err) {
    ctx.toast?.(`FPS Studio: could not read ${MODULE_ROOT}/assets.json (${err?.message || err})`);
  }

  return ctx.mountMotionWorkspace(container, {
    defaultTab: 'fps',
    viewportMode: 'split',
    fpsContext: `${MODULE_ROOT}/source/motion/fps/fps-context.json`,
    camera: {
      fovDeg: 90,
      nearM: 0.05,
      aspect: 16 / 9,
      eyeAnchorM: [0, 1.32, 0],
      fpsOffset: [0, -0.17, 0.03],
      crosshair: true,
      safeZone: true,
    },
    animations: {
      specDir: `${MODULE_ROOT}/source/motion/fps`,
      includeEmbedded: true,
      embeddedPrefix: 'FPS_',
      default: 'FPS_Idle',
    },
    ...baseCfg,
    characters,
    weapons,
  });
}
