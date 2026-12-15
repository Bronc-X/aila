const fs = require("node:fs");
const path = require("node:path");
const { spawnSync } = require("node:child_process");

const { chromium } = require(
  "C:\\Program Files\\CodexDesktop\\resources\\cua_node\\bin\\node_modules\\playwright"
);

const mode = process.argv[2];
const rawRoot =
  process.env.CASE_CAPTURE_RAW_DIR ||
  "D:\\Toni\\deliverables\\aila-case-capture-2026-09-11\\raw";
const chromePath = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const ffmpegPath = "D:\\Tools\\ffmpeg\\bin\\ffmpeg.exe";
const captureWidth = Number(process.env.CASE_CAPTURE_WIDTH || 1440);
const captureHeight = Number(process.env.CASE_CAPTURE_HEIGHT || 900);
const captureFps = Number(process.env.CASE_CAPTURE_FPS || 12);
const captureCrf = String(process.env.CASE_CAPTURE_CRF || 16);
const capturePreset = process.env.CASE_CAPTURE_PRESET || "slow";

fs.mkdirSync(rawRoot, { recursive: true });

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function cleanDir(dir) {
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
}

function transcode(input, output) {
  const result = spawnSync(
    ffmpegPath,
    [
      "-y",
      "-hide_banner",
      "-loglevel",
      "warning",
      "-i",
      input,
      "-vf",
      "scale=trunc(iw/2)*2:trunc(ih/2)*2",
      "-c:v",
      "libx264",
      "-preset",
      capturePreset,
      "-crf",
      captureCrf,
      "-pix_fmt",
      "yuv420p",
      "-profile:v",
      "high",
      "-level",
      "4.2",
      "-movflags",
      "+faststart",
      output,
    ],
    { stdio: "inherit" }
  );
  if (result.status !== 0) {
    throw new Error(`ffmpeg failed for ${input}`);
  }
}

async function recordWeb(name, flow) {
  const videoDir = path.join(rawRoot, `${name}-video`);
  cleanDir(videoDir);
  const browser = await chromium.launch({
    executablePath: chromePath,
    headless: true,
    args: ["--disable-features=Translate", "--hide-scrollbars"],
  });
  const context = await browser.newContext({
    viewport: { width: captureWidth, height: captureHeight },
    recordVideo: {
      dir: videoDir,
      size: { width: captureWidth, height: captureHeight },
    },
    acceptDownloads: true,
    locale: "zh-CN",
  });
  const page = await context.newPage();
  const video = page.video();
  await flow(page);
  await sleep(1500);
  await context.close();
  const recordedPath = await video.path();
  await browser.close();
  const output = path.join(rawRoot, `${name}.mp4`);
  transcode(recordedPath, output);
  console.log(output);
}

async function startFrameRecorder(page, name, fps = 4) {
  const frameDir = path.join(rawRoot, `${name}-frames`);
  cleanDir(frameDir);
  let running = true;
  let index = 0;
  const interval = Math.round(1000 / fps);
  const loop = (async () => {
    while (running) {
      const started = Date.now();
      try {
        await page.screenshot({
          path: path.join(frameDir, `frame-${String(index).padStart(6, "0")}.jpg`),
          type: "jpeg",
          quality: 92,
        });
        index += 1;
      } catch (error) {
        if (running) {
          console.error(`frame capture warning: ${error.message}`);
        }
      }
      await sleep(Math.max(10, interval - (Date.now() - started)));
    }
  })();

  return async () => {
    running = false;
    await loop;
    if (index < 2) {
      throw new Error(`Not enough frames captured for ${name}: ${index}`);
    }
    const output = path.join(rawRoot, `${name}.mp4`);
    const result = spawnSync(
      ffmpegPath,
      [
        "-y",
        "-hide_banner",
        "-loglevel",
        "warning",
        "-framerate",
        String(fps),
        "-i",
        path.join(frameDir, "frame-%06d.jpg"),
        "-vf",
        "scale=trunc(iw/2)*2:trunc(ih/2)*2",
        "-c:v",
        "libx264",
        "-preset",
        capturePreset,
        "-crf",
        captureCrf,
        "-pix_fmt",
        "yuv420p",
        "-profile:v",
        "high",
        "-level",
        "4.2",
        "-movflags",
        "+faststart",
        output,
      ],
      { stdio: "inherit" }
    );
    if (result.status !== 0) {
      throw new Error(`frame encoding failed for ${name}`);
    }
    console.log(`${output} (${index} frames)`);
  };
}

async function recordDewu() {
  await recordWeb("dewu-local-real-flow", async (page) => {
    await page.goto("http://127.0.0.1:8001/?lang=zh", {
      waitUntil: "networkidle",
      timeout: 60000,
    });
    await sleep(2500);
    await page.goto("http://127.0.0.1:8001/import?lang=zh&tool=cutout", {
      waitUntil: "networkidle",
      timeout: 60000,
    });
    await sleep(1800);

    await page
      .locator("#file-input")
      .setInputFiles(
        "D:\\Toni\\code\\得物生图\\data\\regression_cases\\default\\input_01.png"
      );
    await sleep(1800);
    await Promise.all([
      page.waitForURL(/\/batches\//, { timeout: 60000 }),
      page.locator("#submit-button").click(),
    ]);
    await sleep(1800);

    await page.locator(".comparison-view").waitFor({
      state: "visible",
      timeout: 180000,
    });
    await sleep(3500);

    const comparison = page.locator("#comparisonSlider");
    const box = await comparison.boundingBox();
    if (box) {
      await page.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.5);
      await page.mouse.down();
      await page.mouse.move(box.x + box.width * 0.08, box.y + box.height * 0.5, {
        steps: 90,
      });
      await page.mouse.up();
      await sleep(5200);
      await page.mouse.move(box.x + box.width * 0.12, box.y + box.height * 0.5);
      await page.mouse.down();
      await page.mouse.move(box.x + box.width * 0.92, box.y + box.height * 0.5, {
        steps: 110,
      });
      await page.mouse.up();
      await sleep(5200);
      await page.mouse.move(box.x + box.width * 0.92, box.y + box.height * 0.5);
      await page.mouse.down();
      await page.mouse.move(box.x + box.width * 0.08, box.y + box.height * 0.5, {
        steps: 110,
      });
      await page.mouse.up();
      await sleep(5200);
      await page.mouse.move(box.x + box.width * 0.08, box.y + box.height * 0.5);
      await page.mouse.down();
      await page.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.5, {
        steps: 70,
      });
      await page.mouse.up();
    }
    await sleep(5200);

    const zipLink = page.locator('a[href$="/zip"]');
    if ((await zipLink.count()) === 1) {
      await zipLink.scrollIntoViewIfNeeded();
    }
    await sleep(3000);
    await page.goto("http://127.0.0.1:8001/backgrounds?lang=zh", {
      waitUntil: "networkidle",
      timeout: 60000,
    });
    await sleep(2500);
  });
}

async function recordBidCraft() {
  const browser = await chromium.connectOverCDP("http://127.0.0.1:9224", {
    timeout: 120000
  });
  const page = browser.contexts()[0].pages()[0];
  await page.bringToFront();
  await page.setViewportSize({ width: captureWidth, height: captureHeight }).catch(() => {});
  await page.goto("http://127.0.0.1:8710/", {
    waitUntil: "networkidle",
    timeout: 60000,
  });
    const stop = await startFrameRecorder(
      page,
      "bidcraft-electron-real-flow",
      captureFps
    );
  try {
    await sleep(2500);
    const newButton = page.getByRole("button", { name: "新建标书" });
    if ((await newButton.count()) === 1) {
      await newButton.click();
    }
    await sleep(1000);
    await page
      .getByPlaceholder("项目名称")
      .fill("智慧园区设备巡检与运维服务采购项目");
    await page
      .locator('input[type="file"]')
      .setInputFiles(
        "D:\\Toni\\deliverables\\capture-inputs\\bidcraft-demo-tender.txt"
      );
    await sleep(1800);
    await page.getByRole("button", { name: "一键生成标书" }).click();

    await page.getByRole("button", { name: "导出 Word" }).waitFor({
      state: "visible",
      timeout: 240000,
    });
    await sleep(3500);

    const technicalTab = page.getByText("技术标", { exact: true });
    if ((await technicalTab.count()) === 1) {
      await technicalTab.click();
      await sleep(2600);
    }
    await page.mouse.wheel(0, 650);
    await sleep(1800);
    await page.mouse.wheel(0, -650);
    await sleep(1500);

    const exportButton = page.getByRole("button", { name: "导出 Word" });
    if ((await exportButton.count()) === 1) {
      const downloadPromise = page.waitForEvent("download", { timeout: 60000 });
      await exportButton.click();
      await downloadPromise.catch(() => null);
    }
    await sleep(2500);

    const taskButton = page.getByRole("button", { name: "任务进度" });
    if ((await taskButton.count()) === 1) {
      await taskButton.click();
      await sleep(2200);
    }
  } finally {
    await stop();
    await browser.close();
  }
}

async function recordCosic() {
  const browser = await chromium.connectOverCDP("http://127.0.0.1:9225", {
    timeout: 120000
  });
  const page = browser.contexts()[0].pages()[0];
  await page.bringToFront();
  await page.setViewportSize({ width: captureWidth, height: captureHeight }).catch(() => {});
  await page.locator(".app-shell").waitFor({ state: "visible", timeout: 60000 });
  const runtime = await page.evaluate(async () => {
    if (!window.cosic?.getBootstrap) {
      return { available: false };
    }

    const bootstrap = await window.cosic.getBootstrap();
    return {
      available: true,
      librarySource: bootstrap.libraryContext.source,
      musicStatus:
        bootstrap.bridge.capabilities.find((capability) => capability.id === "music")
          ?.status ?? "missing"
    };
  });
  if (
    !runtime.available ||
    runtime.librarySource !== "live" ||
    runtime.musicStatus !== "online"
  ) {
    await browser.close();
    throw new Error(
      `Cosic live bridge is required for recording (library=${runtime.librarySource ?? "unavailable"}, music=${runtime.musicStatus ?? "unavailable"})`
    );
  }
  const stop = await startFrameRecorder(page, "cosic-electron-local-flow", captureFps);
  try {
    await sleep(3500);

    const theme = page.locator(".theme-toggle-button");
    if ((await theme.count()) === 1) {
      await theme.click();
    }
    await sleep(3000);

    const next = page.locator('button[aria-label="Next track"]');
    if ((await next.count()) === 1) {
      await next.click();
    }
    await sleep(3200);

    const lyrics = page.locator(".deck-lyrics-button");
    if ((await lyrics.count()) === 1) {
      await lyrics.click();
      await sleep(4200);
      const closeLyrics = page.locator(".deck-lyrics-button");
      if ((await closeLyrics.count()) === 1) {
        await closeLyrics.click();
      }
    }
    await sleep(2600);

    const weather = page.locator(".weather-mini-trigger");
    if ((await weather.count()) === 1) {
      await weather.click();
      await sleep(4200);
      const closeWeather = page.locator(".weather-close-button");
      if ((await closeWeather.count()) === 1) {
        await closeWeather.click();
      }
    }
    await sleep(2400);

    const thirdTrack = page
      .locator(".playlist-track-row")
      .filter({ hasText: "Weather Desk After Hours" });
    if ((await thirdTrack.count()) === 1) {
      await thirdTrack.click();
    }
    await sleep(3200);

    const randomTab = page
      .locator(".queue-rail-tab")
      .filter({ hasText: "随机" });
    if ((await randomTab.count()) === 1) {
      await randomTab.click();
    }
    await sleep(2800);
    const currentTab = page
      .locator(".queue-rail-tab")
      .filter({ hasText: "当前" });
    if ((await currentTab.count()) === 1) {
      await currentTab.click();
    }
    await sleep(2400);

    const composer = page.locator("textarea.curator-input");
    if ((await composer.count()) === 1) {
      await composer.fill("给我一组适合两小时专注工作的音乐");
    }
    await sleep(3000);
  } finally {
    await stop();
    await browser.close();
  }
}

async function recordLusie() {
  await recordWeb("lusie-production-real-flow", async (page) => {
    const localStlPath = process.env.LUSIE_LOCAL_STL_PATH;
    if (localStlPath && fs.existsSync(localStlPath)) {
      const stlBytes = fs.readFileSync(localStlPath);
      await page.route("**/api/lusie/runs/**/download/stl*", async (route) => {
        await route.fulfill({
          status: 200,
          contentType: "model/stl",
          headers: {
            "Access-Control-Allow-Origin": "*",
            "Cache-Control": "no-store"
          },
          body: stlBytes
        });
      });
    }

    const targetRunId =
      process.env.LUSIE_RUN_ID ||
      "e07c87a2-59b5-482f-bcab-48c0cfb723e4";
    const skipGeneration = process.env.LUSIE_SKIP_GENERATION === "1";
    await page.goto("https://www.toni.asia/lusie/ai/configure", {
      waitUntil: "networkidle",
      timeout: 90000,
    });
    await sleep(2800);

    if (!skipGeneration) {
      const aircraft = page.getByRole("button", { name: "飞行器" });
      if ((await aircraft.count()) === 1) {
        await aircraft.click();
        await sleep(1200);
      }
      const jet = page
        .getByRole("button")
        .filter({ hasText: "现代战机" });
      if ((await jet.count()) === 1) {
        await jet.click();
        await sleep(1200);
      }
      const marking = page.getByPlaceholder("可选，例如 TONI ASIA");
      if ((await marking.count()) === 1) {
        await marking.fill("AILA 11");
      }
      await sleep(1200);

      await page.getByRole("button", { name: "生成概念图" }).click();
      await page.waitForURL(/\/lusie\/ai\/concept/, { timeout: 300000 });
      await sleep(7000);
    }

    if (!localStlPath && process.env.LUSIE_ALLOW_PLACEHOLDER !== "1") {
      await page.goto("https://www.toni.asia/lusie/ai/history", {
        waitUntil: "networkidle",
        timeout: 90000
      });
      await sleep(5500);
      await page.mouse.wheel(0, 700);
      await sleep(3500);
      await page.mouse.wheel(0, 700);
      await sleep(3500);
      return;
    }

    await page.goto(
      `https://www.toni.asia/lusie/ai/download/${targetRunId}`,
      { waitUntil: "networkidle", timeout: 90000 }
    );
    await page.locator(".success-view canvas").waitFor({
      state: "visible",
      timeout: 30000
    }).catch(() => {});
    await sleep(9000);

    for (const label of ["侧视", "俯视", "连接位", "正视"]) {
      const chip = page.getByRole("button", { name: label });
      if ((await chip.count()) === 1) {
        await chip.click();
        await sleep(3600);
      }
    }
  });
}

const actions = {
  dewu: recordDewu,
  bidcraft: recordBidCraft,
  cosic: recordCosic,
  lusie: recordLusie,
};

if (!actions[mode]) {
  console.error("Usage: node capture-real-case-videos.cjs <dewu|bidcraft|cosic|lusie>");
  process.exit(2);
}

actions[mode]().catch((error) => {
  console.error(error);
  process.exit(1);
});
