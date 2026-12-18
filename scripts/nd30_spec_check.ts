import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

interface BodyParagraph {
  text: string;
  align?: "left" | "center" | "both";
  bold?: boolean;
  italic?: boolean;
  indent?: boolean;
  bold_prefix?: string;
}

interface Nd30DocumentSpec {
  governing_org?: string;
  issuing_org: string;
  doc_number: string;
  location: string;
  date_str: string;
  doc_type?: string;
  subject: string;
  body_paragraphs: Array<string | BodyParagraph>;
  recipients: string[];
  signer_role: string;
  signer_name: string;
  font_size_pt?: number;
}

interface ValidationResult {
  passed: boolean;
  errors: string[];
  warnings: string[];
}

function validateSpec(spec: Nd30DocumentSpec): ValidationResult {
  const errors: string[] = [];
  const warnings: string[] = [];

  if (!spec.issuing_org || spec.issuing_org.trim().length === 0) {
    errors.push("Missing required field: issuing_org");
  }
  if (!spec.doc_number || !spec.doc_number.includes("/")) {
    errors.push("Invalid doc_number: expected format like '01/2026/QD-VBC'");
  }
  if (!spec.location || spec.location.trim().length === 0) {
    errors.push("Missing required field: location");
  }
  if (!spec.date_str || spec.date_str.trim().length === 0) {
    errors.push("Missing required field: date_str");
  }
  if (!spec.subject || spec.subject.trim().length === 0) {
    errors.push("Missing required field: subject");
  }
  if (!Array.isArray(spec.body_paragraphs) || spec.body_paragraphs.length === 0) {
    errors.push("body_paragraphs must be a non-empty array");
  }
  if (!Array.isArray(spec.recipients) || spec.recipients.length === 0) {
    errors.push("recipients must be a non-empty array");
  }
  if (!spec.signer_role || spec.signer_role.trim().length === 0) {
    errors.push("Missing required field: signer_role");
  }
  if (!spec.signer_name || spec.signer_name.trim().length === 0) {
    errors.push("Missing required field: signer_name");
  }

  const fontSize = spec.font_size_pt ?? 14;
  if (fontSize !== 13 && fontSize !== 14) {
    errors.push(`Invalid font_size_pt (${fontSize}): ND 30 requires 13 or 14 pt`);
  }

  if (!spec.doc_type) {
    warnings.push("doc_type is empty (valid for Cong van; required for Quyet dinh/Thong bao)");
  }

  return {
    passed: errors.length === 0,
    errors,
    warnings,
  };
}

function main(): void {
  const currentDir = path.dirname(fileURLToPath(import.meta.url));
  const repoRoot = path.resolve(currentDir, "..");

  const args = process.argv.slice(2);
  let inputPath = path.join(repoRoot, "templates", "sample-quyet-dinh.json");
  for (let i = 0; i < args.length; i += 1) {
    if ((args[i] === "-i" || args[i] === "--input") && args[i + 1]) {
      inputPath = path.resolve(args[i + 1]);
      i += 1;
    } else if (!args[i].startsWith("-")) {
      inputPath = path.resolve(args[i]);
    }
  }

  if (!fs.existsSync(inputPath)) {
    console.error(`[FAIL] Input spec not found: ${inputPath}`);
    process.exit(1);
  }

  const raw = fs.readFileSync(inputPath, "utf-8");
  const spec = JSON.parse(raw) as Nd30DocumentSpec;
  const result = validateSpec(spec);

  for (const warn of result.warnings) {
    console.log(`[WARN] ${warn}`);
  }
  for (const err of result.errors) {
    console.error(`[FAIL] ${err}`);
  }

  if (!result.passed) {
    process.exit(1);
  }

  console.log(`[PASS] ND30 spec valid: ${path.basename(inputPath)} (font_size_pt=${spec.font_size_pt ?? 14})`);
}

main();
