import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

function escapeHtml(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function renderBodyParagraph(item) {
  if (typeof item === "string") {
    return `<p class="align-both indent">${escapeHtml(item)}</p>`;
  }
  const text = String(item.text || "");
  const align = item.align || "both";
  const classes = [`align-${align}`];
  if (item.indent !== false) {
    classes.push("indent");
  }
  if (item.bold) {
    classes.push("bold");
  }
  if (item.italic) {
    classes.push("italic");
  }

  const prefix = item.bold_prefix ? String(item.bold_prefix) : "";
  let innerHtml = escapeHtml(text);
  if (prefix && text.startsWith(prefix)) {
    const rest = text.slice(prefix.length);
    innerHtml = `<span class="bold">${escapeHtml(prefix)}</span>${escapeHtml(rest)}`;
  }

  return `<p class="${classes.join(" ")}">${innerHtml}</p>`;
}

export function renderNd30Html(spec, templateHtml) {
  const fontSizePt = spec.font_size_pt === 13 ? 13 : 14;
  const governingHtml = spec.governing_org
    ? `<div class="governing-org">${escapeHtml(spec.governing_org)}</div>`
    : "";
  const docTypeHtml = spec.doc_type
    ? `<div class="doc-type">${escapeHtml(spec.doc_type)}</div>`
    : "";
  const bodyHtml = (spec.body_paragraphs || []).map(renderBodyParagraph).join("\n      ");
  const recipientsHtml = (spec.recipients || ["Lưu: VT."])
    .map((r) => `<p class="recipient-item">- ${escapeHtml(r)}</p>`)
    .join("\n        ");

  return templateHtml
    .replaceAll("{{FONT_SIZE_PT}}", String(fontSizePt))
    .replaceAll("{{DOC_TYPE}}", escapeHtml(spec.doc_type || "VĂN BẢN"))
    .replaceAll("{{DOC_NUMBER}}", escapeHtml(spec.doc_number || ""))
    .replaceAll("{{GOVERNING_ORG_HTML}}", governingHtml)
    .replaceAll("{{ISSUING_ORG}}", escapeHtml(spec.issuing_org || ""))
    .replaceAll("{{LOCATION}}", escapeHtml(spec.location || ""))
    .replaceAll("{{DATE_STR}}", escapeHtml(spec.date_str || ""))
    .replaceAll("{{DOC_TYPE_HTML}}", docTypeHtml)
    .replaceAll("{{SUBJECT}}", escapeHtml(spec.subject || ""))
    .replaceAll("{{BODY_HTML}}", bodyHtml)
    .replaceAll("{{RECIPIENTS_HTML}}", recipientsHtml)
    .replaceAll("{{SIGNER_ROLE}}", escapeHtml(spec.signer_role || ""))
    .replaceAll("{{SIGNER_NAME}}", escapeHtml(spec.signer_name || ""));
}

function main() {
  const currentDir = path.dirname(fileURLToPath(import.meta.url));
  const repoRoot = path.resolve(currentDir, "..");

  const args = process.argv.slice(2);
  let inputPath = "";
  let outputPath = "";

  for (let i = 0; i < args.length; i += 1) {
    if ((args[i] === "-i" || args[i] === "--input") && args[i + 1]) {
      inputPath = path.resolve(args[i + 1]);
      i += 1;
    } else if ((args[i] === "-o" || args[i] === "--output") && args[i + 1]) {
      outputPath = path.resolve(args[i + 1]);
      i += 1;
    }
  }

  if (!inputPath) {
    inputPath = path.join(repoRoot, "templates", "sample-quyet-dinh.json");
  }
  if (!outputPath) {
    console.error("Usage: node scripts/nd30_html_export.js -i <spec.json> -o <output.html>");
    process.exit(1);
  }

  const templatePath = path.join(repoRoot, "templates", "nd30-a4-template.html");
  const spec = JSON.parse(fs.readFileSync(inputPath, "utf-8"));
  const templateHtml = fs.readFileSync(templatePath, "utf-8");
  const rendered = renderNd30Html(spec, templateHtml);

  fs.mkdirSync(path.dirname(outputPath), { recursive: true });
  fs.writeFileSync(outputPath, rendered, "utf-8");
  console.log(`[OK] Exported ND30 A4 HTML: ${outputPath}`);
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  main();
}
