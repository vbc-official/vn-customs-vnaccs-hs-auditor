#!/usr/bin/env node
/**
 * Quy doi tri gia CIF Incoterms 2020 sang VND va so sanh thue nhap khau
 * khi co va khong co C/O uu dai (tuong thich Node 26 ESM type-stripping).
 */

import { fileURLToPath } from "node:url";

interface CalcInput {
  incoterm: string;
  amount: number;
  freight: number;
  insurance: number;
  inland: number;
  exportFee: number;
  fx: number;
  mfnRatePct: number;
  coRatePct: number;
  exciseRatePct: number;
  vatRatePct: number;
  json: boolean;
}

interface TaxBreakdown {
  importDutyVnd: number;
  exciseTaxVnd: number;
  vatTaxVnd: number;
  totalTaxVnd: number;
}

function parseArgs(argv: string[]): CalcInput {
  const getVal = (flag: string, fallback: string): string => {
    const idx = argv.indexOf(flag);
    if (idx !== -1 && idx + 1 < argv.length) {
      return argv[idx + 1];
    }
    return fallback;
  };

  if (argv.includes("--help") || argv.includes("-h")) {
    console.log(
      "Su dung: node scripts/incoterms_cif_calculator.ts --incoterm FOB --amount 25000 --freight 1200 --insurance 150 --fx 25400 --mfn 15 --co 0 --vat 10 [--excise 0] [--inland 0] [--export-fee 0] [--json]"
    );
    process.exit(0);
  }

  return {
    incoterm: getVal("--incoterm", "FOB").toUpperCase().trim(),
    amount: Number(getVal("--amount", "0")),
    freight: Number(getVal("--freight", "0")),
    insurance: Number(getVal("--insurance", "0")),
    inland: Number(getVal("--inland", "0")),
    exportFee: Number(getVal("--export-fee", "0")),
    fx: Number(getVal("--fx", "25400")),
    mfnRatePct: Number(getVal("--mfn", "0")),
    coRatePct: Number(getVal("--co", "0")),
    exciseRatePct: Number(getVal("--excise", "0")),
    vatRatePct: Number(getVal("--vat", "10")),
    json: argv.includes("--json"),
  };
}

function computeCifForeign(input: CalcInput): number {
  switch (input.incoterm) {
    case "EXW":
      return input.amount + input.inland + input.exportFee + input.freight + input.insurance;
    case "FCA":
    case "FOB":
      return input.amount + input.freight + input.insurance;
    case "CFR":
    case "CPT":
      return input.amount + input.insurance;
    case "CIF":
    case "CIP":
      return input.amount;
    default:
      throw new Error(`Dieu kien Incoterms 2020 khong hop le: ${input.incoterm}`);
  }
}

function computeTaxes(
  cifVnd: number,
  importRatePct: number,
  exciseRatePct: number,
  vatRatePct: number
): TaxBreakdown {
  const importDutyVnd = Math.round(cifVnd * (importRatePct / 100));
  const exciseTaxVnd = Math.round((cifVnd + importDutyVnd) * (exciseRatePct / 100));
  const vatTaxVnd = Math.round((cifVnd + importDutyVnd + exciseTaxVnd) * (vatRatePct / 100));
  return {
    importDutyVnd,
    exciseTaxVnd,
    vatTaxVnd,
    totalTaxVnd: importDutyVnd + exciseTaxVnd + vatTaxVnd,
  };
}

function main(): void {
  const scriptPath = fileURLToPath(import.meta.url);
  const input = parseArgs(process.argv.slice(2));
  const cifForeign = computeCifForeign(input);
  const cifVnd = Math.round(cifForeign * input.fx);

  const withoutCo = computeTaxes(cifVnd, input.mfnRatePct, input.exciseRatePct, input.vatRatePct);
  const withCo = computeTaxes(cifVnd, input.coRatePct, input.exciseRatePct, input.vatRatePct);
  const importDutySavingsVnd = withoutCo.importDutyVnd - withCo.importDutyVnd;
  const totalTaxSavingsVnd = withoutCo.totalTaxVnd - withCo.totalTaxVnd;

  const output = {
    script: scriptPath,
    incoterm: input.incoterm,
    invoiceAmountForeign: input.amount,
    freightForeign: input.freight,
    insuranceForeign: input.insurance,
    exchangeRateVnd: input.fx,
    cifForeign: Number(cifForeign.toFixed(2)),
    cifVnd,
    withoutCo,
    withCo,
    importDutySavingsVnd,
    totalTaxSavingsVnd,
  };

  if (input.json) {
    console.log(JSON.stringify(output, null, 2));
    return;
  }

  console.log("========================================================================");
  console.log("QUY DOI TRI GIA HAI QUAN CIF INCOTERMS 2020 & SO SANH THUE CO / MFN");
  console.log("------------------------------------------------------------------------");
  console.log(`Dieu kien giao hang     : ${output.incoterm}`);
  console.log(`Tri gia hoa don         : ${output.invoiceAmountForeign.toLocaleString("en-US")}`);
  console.log(`Cuoc van tai quoc te    : ${output.freightForeign.toLocaleString("en-US")}`);
  console.log(`Phi bao hiem            : ${output.insuranceForeign.toLocaleString("en-US")}`);
  console.log(`Tri gia CIF ngoai te    : ${output.cifForeign.toLocaleString("en-US")}`);
  console.log(`Ty gia tinh thue        : ${output.exchangeRateVnd.toLocaleString("en-US")} VND`);
  console.log(`Tri gia tinh thue CIF   : ${output.cifVnd.toLocaleString("en-US")} VND`);
  console.log("------------------------------------------------------------------------");
  console.log(
    `[Khong C/O - MFN ${input.mfnRatePct}%]  Thue NK: ${withoutCo.importDutyVnd.toLocaleString("en-US")} | TTDB: ${withoutCo.exciseTaxVnd.toLocaleString("en-US")} | VAT: ${withoutCo.vatTaxVnd.toLocaleString("en-US")} | Tong: ${withoutCo.totalTaxVnd.toLocaleString("en-US")} VND`
  );
  console.log(
    `[Co C/O    - Uu dai ${input.coRatePct}%] Thue NK: ${withCo.importDutyVnd.toLocaleString("en-US")} | TTDB: ${withCo.exciseTaxVnd.toLocaleString("en-US")} | VAT: ${withCo.vatTaxVnd.toLocaleString("en-US")} | Tong: ${withCo.totalTaxVnd.toLocaleString("en-US")} VND`
  );
  console.log("------------------------------------------------------------------------");
  console.log(`Tiet kiem thue NK       : ${importDutySavingsVnd.toLocaleString("en-US")} VND`);
  console.log(`Tong tiet kiem thue     : ${totalTaxSavingsVnd.toLocaleString("en-US")} VND`);
  console.log("========================================================================");
}

main();
