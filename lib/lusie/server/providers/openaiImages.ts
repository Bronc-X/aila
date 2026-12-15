import type { Concept, ModelRequest } from "../types";
import { buildImagePrompt } from "./prompt";

interface OpenAIImageItem {
  b64_json?: string;
  url?: string;
}

interface OpenAIImageResponse {
  data?: OpenAIImageItem[];
}

interface OpenAIResponsesImageCall {
  type?: string;
  result?: string;
}

interface OpenAIResponsesResponse {
  output?: OpenAIResponsesImageCall[];
}

interface OpenAiConceptOptions {
  onConceptDone?: (concept: Concept, index: number, total: number) => void;
}

type ImageFetch = (url: string, init: RequestInit) => Promise<Response>;

export async function openAiConcepts(input: ModelRequest, runId: string, options: OpenAiConceptOptions = {}, imageFetch: ImageFetch = fetch): Promise<Concept[]> {
  const config = getImageProviderConfig();

  const variants: Array<"A" | "B"> = ["A", "B"];
  let completed = 0;
  const concepts: Concept[] = [];
  for (const variant of variants) {
    const concept = await generateConcept(input, variant, config, imageFetch);
    completed += 1;
    options.onConceptDone?.(concept, completed, variants.length);
    concepts.push(concept);
  }

  return concepts.map((concept) => ({ ...concept, id: `${concept.id}-${runId.slice(0, 6)}` }));
}

async function generateConcept(
  input: ModelRequest,
  variant: "A" | "B",
  config: ImageProviderConfig,
  imageFetch: ImageFetch
): Promise<Concept> {
  const prompt = buildImagePrompt(input, variant);
  const response = config.wireApi === "responses"
    ? await fetchWithTransientRetry(imageFetch, `${config.baseUrl}/responses`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${config.apiKey}`,
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          model: config.model,
          input: prompt,
          tools: [{ type: "image_generation", action: "generate" }],
          reasoning: { effort: config.reasoningEffort },
          store: false
        })
      })
    : await fetchWithTransientRetry(imageFetch, `${config.baseUrl}/images/generations`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${config.apiKey}`,
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          model: config.model,
          prompt,
          size: "1024x1024"
        })
      });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`OpenAI image generation failed: ${response.status} ${detail}`);
  }

  const json = (await response.json()) as OpenAIImageResponse & OpenAIResponsesResponse;
  const imageUrl = config.wireApi === "responses"
    ? responseImageDataUrl(json)
    : json.data?.[0]?.b64_json
      ? `data:image/png;base64,${json.data[0].b64_json}`
      : json.data?.[0]?.url;

  if (!imageUrl) {
    throw new Error("OpenAI image generation returned no image");
  }

  return {
    id: `concept-${variant.toLowerCase()}`,
    title: variant === "A" ? "推荐建模图" : "备选参考图",
    imageUrl,
    prompt,
    feedback: conceptFeedback(input, variant)
  };
}

export async function reviseOpenAiConcept(input: ModelRequest, concept: Concept, instruction: string, imageFetch: ImageFetch = fetch): Promise<Concept> {
  const config = getImageProviderConfig();
  const trimmed = instruction.trim();
  if (!trimmed) {
    throw new Error("请先写下想修改的地方。");
  }

  const prompt = buildRevisionPrompt(input, concept, trimmed);
  const response = config.wireApi === "responses"
    ? await fetchWithTransientRetry(imageFetch, `${config.baseUrl}/responses`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${config.apiKey}`,
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          model: config.model,
          input: [{
            role: "user",
            content: [
              { type: "input_text", text: prompt },
              { type: "input_image", image_url: concept.imageDataUrl ?? concept.imageUrl }
            ]
          }],
          tools: [{ type: "image_generation", action: "edit" }],
          reasoning: { effort: config.reasoningEffort },
          store: false
        })
      })
    : await imageFetch(`${config.baseUrl}/images/edits`, await buildImageEditRequest(config.apiKey, config.model, prompt, concept.imageDataUrl ?? concept.imageUrl, imageFetch));

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`OpenAI image revision failed: ${response.status} ${detail}`);
  }

  const json = (await response.json()) as OpenAIImageResponse & OpenAIResponsesResponse;
  const imageUrl = config.wireApi === "responses"
    ? responseImageDataUrl(json)
    : json.data?.[0]?.b64_json
      ? `data:image/png;base64,${json.data[0].b64_json}`
      : json.data?.[0]?.url;

  if (!imageUrl) {
    throw new Error("OpenAI image revision returned no image");
  }

  return {
    id: `${concept.id}-rev-${Date.now().toString(36)}`,
    title: "修改后的建模图",
    imageUrl,
    prompt,
    feedback: `已按你的描述调整：${trimmed}`
  };
}

interface ImageProviderConfig {
  apiKey: string;
  baseUrl: string;
  model: string;
  reasoningEffort: string;
  wireApi: "images" | "responses";
}

function getImageProviderConfig(): ImageProviderConfig {
  const apiKey = process.env.OPENAI_API_KEY ?? process.env.GPT_API_KEY;
  if (!apiKey) {
    throw new Error("OPENAI_API_KEY is missing");
  }

  const wireApi = (process.env.OPENAI_WIRE_API ?? "responses").trim().toLowerCase();
  return {
    apiKey,
    baseUrl: (process.env.OPENAI_BASE_URL ?? process.env.GPT_API_BASE_URL ?? "https://testvideo.site/v1").replace(/\/+$/, ""),
    model: process.env.OPENAI_IMAGE_MODEL ?? process.env.GPT_IMAGE_MODEL ?? process.env.OPENAI_MODEL ?? "gpt-5.5",
    reasoningEffort: process.env.OPENAI_REASONING_EFFORT ?? "xhigh",
    wireApi: wireApi === "images" ? "images" : "responses"
  };
}

function responseImageDataUrl(json: OpenAIResponsesResponse) {
  const result = json.output?.find((item) => item.type === "image_generation_call")?.result;
  return result ? `data:image/png;base64,${result}` : undefined;
}

async function fetchWithTransientRetry(imageFetch: ImageFetch, url: string, init: RequestInit) {
  const retryableStatuses = new Set([429, 500, 502, 503, 504]);

  for (let attempt = 0; attempt < 3; attempt += 1) {
    const response = await imageFetch(url, init);
    if (response.ok || !retryableStatuses.has(response.status) || attempt === 2) {
      return response;
    }

    await response.text().catch(() => "");
    await new Promise((resolve) => setTimeout(resolve, 1000 * (attempt + 1)));
  }

  throw new Error("OpenAI image request failed after retries");
}

function conceptFeedback(input: ModelRequest, variant: "A" | "B") {
  const subject = feedbackSubjects[input.subtype] ?? "主体";
  const colorway = `${colorLabel(input.primaryColor)}为主，${colorLabel(input.accentColor)}点缀`;
  const labelCopy = input.label ? `编号 ${input.label} 已作为小面积标记融入外壳。` : "未加入额外编号标记。";

  if (variant === "A") {
    return `${subject}以低位三分之四视角呈现，主体完整、遮挡少，轮廓和落地姿态更适合交给 Tripo 生成 STL。${colorway}，${labelCopy}`;
  }

  return `${subject}从略高的展示角度展开，顶面、侧面和结构分区更清楚，适合作为备选或对照图。${colorway}，${labelCopy}`;
}

const feedbackSubjects: Record<string, string> = {
  "race-car": "赛车模型",
  "off-road": "越野车模型",
  "future-sports": "未来跑车模型",
  jet: "现代战机模型",
  airliner: "客机模型",
  biplane: "复古双翼机模型",
  "space-fighter": "固定翼无人机模型",
  warship: "现代舰艇模型",
  sailboat: "近海巡逻艇模型",
  "vintage-ship": "古典帆船模型"
};

const colorNames: Record<string, string> = {
  "#c7352f": "信号红",
  "#245b70": "港湾蓝",
  "#f3ead7": "奶油白",
  "#2e3538": "石墨黑",
  "#e5b843": "救援黄",
  "#2e6a4e": "松针绿"
};

function colorLabel(value: string) {
  return colorNames[value.toLowerCase()] ?? value;
}

function buildRevisionPrompt(input: ModelRequest, concept: Concept, instruction: string) {
  return [
    buildImagePrompt(input, "A"),
    `Revise the existing concept titled "${concept.title}" with these user instructions: ${instruction}.`,
    "Keep the same overall subject, printable hard-surface scale-model style, centered studio composition, and single connected printable geometry.",
    "Apply requested geometry or color changes clearly, while keeping fragile details thickened and attached."
  ].join(" ");
}

async function buildImageEditRequest(apiKey: string, model: string, prompt: string, imageUrl: string, imageFetch: ImageFetch): Promise<RequestInit> {
  let image: { mime: string; extension: string; bytes: Buffer };
  if (imageUrl.startsWith("data:image/")) {
    image = decodeDataImage(imageUrl);
  } else if (imageUrl.startsWith("http://") || imageUrl.startsWith("https://")) {
    image = await downloadImageForEdit(imageUrl, imageFetch);
  } else {
    throw new Error("Concept image must be a data image or HTTP URL");
  }

  const form = new FormData();
  form.append("model", model);
  form.append("prompt", prompt);
  form.append("size", "1024x1024");
  const uploadBytes = new Uint8Array(image.bytes.byteLength);
  uploadBytes.set(image.bytes);
  form.append("image", new Blob([uploadBytes], { type: image.mime }), `concept.${image.extension}`);

  return {
    method: "POST",
    headers: {
      Authorization: `Bearer ${apiKey}`
    },
    body: form
  };
}

function decodeDataImage(imageUrl: string) {
  const [metadata, base64] = imageUrl.split(",", 2);
  if (!base64) {
    throw new Error("Concept image data URL is invalid");
  }

  const match = /^data:(image\/[a-z0-9.+-]+);base64$/i.exec(metadata);
  if (!match) {
    throw new Error("Concept image data URL must be base64 encoded");
  }

  return {
    mime: match[1],
    extension: extensionForMime(match[1]),
    bytes: Buffer.from(base64, "base64")
  };
}

function extensionForMime(mime: string) {
  if (mime === "image/png") return "png";
  if (mime === "image/webp") return "webp";
  return "jpg";
}

async function downloadImageForEdit(imageUrl: string, imageFetch: ImageFetch) {
  const response = await imageFetch(imageUrl, { method: "GET" });
  if (!response.ok) {
    throw new Error(`Concept image download failed: ${response.status}`);
  }

  const mime = normalizeImageMime(response.headers.get("content-type") ?? imageMimeFromUrl(imageUrl));
  return {
    mime,
    extension: extensionForMime(mime),
    bytes: Buffer.from(await response.arrayBuffer())
  };
}

function normalizeImageMime(mime: string) {
  const normalized = mime.split(";")[0]?.trim().toLowerCase();
  if (normalized === "image/png" || normalized === "image/webp" || normalized === "image/jpeg") {
    return normalized;
  }
  return "image/png";
}

function imageMimeFromUrl(imageUrl: string) {
  const pathname = new URL(imageUrl).pathname.toLowerCase();
  if (pathname.endsWith(".webp")) return "image/webp";
  if (pathname.endsWith(".jpg") || pathname.endsWith(".jpeg")) return "image/jpeg";
  return "image/png";
}
