#!/usr/bin/env node
"use strict";

/**
 * Kiem tra tinh hop le hinh thuc va tieu chi xuat xu C/O (Certificate of Origin):
 * - Third-Party Invoicing (hoa don ben thu ba)
 * - Issued Retroactively (cap sau)
 * - Tieu chi xuat xu: WO, PE, RVC >= 40%, CTC (CC/CTH/CTSH)
 */

const fs = require("node:fs");
const path = require("node:path");

function parseDaysBetween(startIso, endIso) {
  if (!startIso || !endIso) return null;
  const start = new Date(`${startIso}T00:00:00Z`);
  const end = new Date(`${endIso}T00:00:00Z`);
  if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime())) return null;
  return Math.round((end.getTime() - start.getTime()) / (1000 * 60 * 60 * 24));
}

function checkOriginCriterion(criterionRaw) {
  const criterion = String(criterionRaw || "").trim().toUpperCase();
  if (!criterion) {
    return { valid: false, level: "FAIL", message: "Thieu tieu chi xuat xu tren C/O." };
  }
  if (criterion === "WO" || criterion === "PE") {
    return { valid: true, level: "PASS", message: `Tieu chi xuat xu hop le: ${criterion}.` };
  }
  if (criterion === "CTC" || criterion === "CC" || criterion === "CTH" || criterion === "CTSH") {
    return { valid: true, level: "PASS", message: `Tieu chi chuyen doi ma HS hop le: ${criterion}.` };
  }
  const rvcMatch = criterion.match(/RVC\s*(?:>=)?\s*(\d+(?:\.\d+)?)\s*%?/);
  if (rvcMatch) {
    const pct = Number(rvcMatch[1]);
    if (pct >= 40) {
      return { valid: true, level: "PASS", message: `Tieu chi RVC dat nguong toi thieu (${pct}% >= 40%).` };
    }
    return { valid: false, level: "FAIL", message: `Tieu chi RVC (${pct}%) thap hon nguong 40%.` };
  }
  return {
    valid: true,
    level: "WARN",
    message: `Tieu chi xuat xu dac thu '${criterion}' can doi chieu them phu luc quy tac xuat xu FTA.`,
  };
}

function validateCo(data) {
  const docs = data.documents || {};
  const inv = docs.commercial_invoice || {};
  const bl = docs.bill_of_lading || {};
  const co = docs.certificate_of_origin || {};
  const exporter = data.exporter || {};

  const checks = [];
  const pushCheck = (level, code, message) => checks.push({ level, code, message });

  if (!co.present) {
    pushCheck("WARN", "CO_ABSENT", "Lo hang khong co C/O. Ap dung thue suat MFN thong thuong.");
    return {
      shipment_id: data.shipment_id || "",
      co_present: false,
      co_valid: false,
      status: "WARN",
      checks,
    };
  }

  // 1. Kiem tra tieu chi xuat xu
  const critRes = checkOriginCriterion(co.origin_criterion);
  pushCheck(critRes.level, "ORIGIN_CRITERION", critRes.message);

  // 2. Kiem tra Third-Party Invoicing
  const invIssuer = String(inv.issuer_name || "").trim().toUpperCase();
  const expName = String(exporter.company_name || "").trim().toUpperCase();
  const isThirdPartyDeclared = Boolean(co.third_party_invoicing);
  const thirdPartyCompany = String(co.third_party_company || "").trim();

  if (invIssuer && expName && invIssuer !== expName) {
    if (!isThirdPartyDeclared || !thirdPartyCompany) {
      pushCheck(
        "FAIL",
        "THIRD_PARTY_MISSING_FLAG",
        "Ben phat hanh Invoice khac nha xuat khau nhung C/O chua danh dau 'Third-Party Invoicing' hoac thieu ten cong ty ben thu ba."
      );
    } else {
      pushCheck(
        "PASS",
        "THIRD_PARTY_OK",
        `Hop le hoa don ben thu ba ('Third-Party Invoicing' voi ${thirdPartyCompany}).`
      );
    }
  } else if (isThirdPartyDeclared) {
    if (!thirdPartyCompany) {
      pushCheck(
        "WARN",
        "THIRD_PARTY_NO_NAME",
        "C/O danh dau 'Third-Party Invoicing' nhung chua ghi ten cong ty phat hanh hoa don."
      );
    } else {
      pushCheck("PASS", "THIRD_PARTY_OK", `Da khai bao ben thu ba: ${thirdPartyCompany}.`);
    }
  } else {
    pushCheck("PASS", "DIRECT_INVOICING", "Hoa don thuong mai phat hanh truc tiep boi nha xuat khau.");
  }

  // 3. Kiem tra Issued Retroactively (cap sau > 3 ngay ke tu ngay On Board)
  const diffDays = parseDaysBetween(bl.on_board_date, co.issue_date);
  const isRetroFlag = Boolean(co.issued_retroactively);
  if (diffDays !== null) {
    if (diffDays > 3 && !isRetroFlag) {
      pushCheck(
        "FAIL",
        "RETROACTIVE_MISSING_FLAG",
        `C/O cap sau ngay giao hang ${diffDays} ngay (> 3 ngay) nhung thieu danh dau 'Issued Retroactively'.`
      );
    } else if (diffDays > 3 && isRetroFlag) {
      pushCheck(
        "PASS",
        "RETROACTIVE_OK",
        `C/O cap sau ${diffDays} ngay va da danh dau hop le 'Issued Retroactively'.`
      );
    } else if (diffDays < 0) {
      pushCheck(
        "WARN",
        "CO_DATE_BEFORE_BL",
        `Ngay cap C/O (${co.issue_date}) truoc ngay On Board (${bl.on_board_date}). Can kiem tra quy dinh tung FTA.`
      );
    } else {
      pushCheck(
        "PASS",
        "ISSUE_DATE_OK",
        `Ngay cap C/O (${co.issue_date}) cach ngay On Board ${diffDays} ngay (trong han cap thong thuong).`
      );
    }
  }

  const hasFail = checks.some((c) => c.level === "FAIL");
  const hasWarn = checks.some((c) => c.level === "WARN");
  const status = hasFail ? "FAIL" : hasWarn ? "WARN" : "PASS";

  return {
    shipment_id: data.shipment_id || "",
    co_present: true,
    co_form: co.form || "",
    co_number: co.number || "",
    co_valid: !hasFail,
    status,
    checks,
  };
}

function main() {
  const argv = process.argv.slice(2);
  if (argv.includes("--help") || argv.includes("-h") || argv.length === 0) {
    console.log("Su dung: node scripts/co_validity_checker.js <duong-dan-file-json> [--json]");
    process.exit(argv.length === 0 ? 1 : 0);
  }

  const asJson = argv.includes("--json");
  const target = argv.find((a) => !a.startsWith("-"));
  if (!target) {
    console.error("Loi: Vui long cung cap duong dan file JSON.");
    process.exit(1);
  }

  const fullPath = path.resolve(target);
  if (!fs.existsSync(fullPath)) {
    console.error(`Loi: Khong tim thay file '${fullPath}'.`);
    process.exit(1);
  }

  const raw = fs.readFileSync(fullPath, "utf8").replace(/^\uFEFF/, "");
  const data = JSON.parse(raw);
  const result = validateCo(data);

  if (asJson) {
    console.log(JSON.stringify(result, null, 2));
  } else {
    console.log("========================================================================");
    console.log(`KIEM TRA HOP LE C/O - LO HANG ${result.shipment_id}`);
    console.log(`Mau C/O: ${result.co_form || "N/A"} | So C/O: ${result.co_number || "N/A"} | Ket qua: ${result.status}`);
    console.log("------------------------------------------------------------------------");
    for (const c of result.checks) {
      console.log(`  [${c.level}] (${c.code}) ${c.message}`);
    }
    console.log("========================================================================");
  }

  process.exit(result.co_valid ? 0 : 2);
}

main();
