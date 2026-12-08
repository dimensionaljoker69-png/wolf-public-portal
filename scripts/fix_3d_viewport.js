// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
const fs = require("fs");
const path = require("path");

const targets = [
  path.join(__dirname, "apps/citadel/index.html"),
  path.join(__dirname, "apps/forge/citadel/index.html")
];

const CSS_OVERRIDE = `
<style id="wolf-3d-unblock-patch">
  /* Unblock Three.js 3D WebGL stage */
  #webgl-container, #three-container, canvas#citadel-canvas, canvas[data-engine="three"] {
    position: fixed !important;
    top: 0 !important;
    left: 0 !important;
    width: 100vw !important;
    height: 100vh !important;
    z-index: 1 !important;
    display: block !important;
    pointer-events: auto !important;
  }

  /* Make DOM 2D overlay containers completely transparent so 3D shows through */
  #board-container, .board-container, #chess-board, .chessboard-wrapper {
    background: transparent !important;
    background-color: transparent !important;
    box-shadow: none !important;
  }

  /* Keep HUD and touch controls above the 3D stage without blanketing the board */
  .wolf-toastie-layer, .hud-panel, .dock-container, #wolf-sticky-dice-card {
    z-index: 100 !important;
  }

  /* If a legacy 2D square grid is hiding the 3D board, make its background transparent */
  .square-55d63, .piece-417db {
    background: transparent !important;
  }
</style>
`;

targets.forEach((file) => {
  if (!fs.existsSync(file)) return;
  let html = fs.readFileSync(file, "utf8");
  if (html.includes("wolf-3d-unblock-patch")) {
    console.log("Already patched:", file);
    return;
  }
  html = html.replace("</head>", `${CSS_OVERRIDE}\n</head>`);
  fs.writeFileSync(file, html, "utf8");
  console.log("3D viewport unblocked in:", file);
});
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
