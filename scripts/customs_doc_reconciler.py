#!/usr/bin/env python3
"""Đối soát chéo chứng từ xuất nhập khẩu trước khi truyền tờ khai VNACCS/VCIS."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


SUPPORTED_INCOTERMS = {"EXW", "FCA", "FOB", "CFR", "CPT", "CIF", "CIP"}
PREPAID_INCOTERMS = {"CFR", "CPT", "CIF", "CIP"}
COLLECT_INCOTERMS = {"EXW", "FCA", "FOB"}
VALID_CO_FORMS = {
    "FORM E",
    "FORM D",
    "FORM AK",
    "FORM AJ",
    "FORM VJ",
    "FORM AI",
    "FORM AANZ",
    "FORM KV",
    "FORM VK",
    "EUR.1",
    "REX",
    "CPTPP",
    "RCEP",
}


def load_shipment(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def compute_cif_foreign(data: dict[str, Any]) -> float:
    incoterm = str(data.get("incoterm", "CIF")).upper().strip()
    invoice = data.get("documents", {}).get("commercial_invoice", {})
    total_amount = float(invoice.get("total_amount", 0.0))
    freight = float(data.get("freight_foreign", 0.0))
    insurance = float(data.get("insurance_foreign", 0.0))
    inland = float(data.get("inland_origin_foreign", 0.0))
    export_fee = float(data.get("export_clearance_foreign", 0.0))

    if incoterm == "EXW":
        return total_amount + inland + export_fee + freight + insurance
    if incoterm in {"FCA", "FOB"}:
        return total_amount + freight + insurance
    if incoterm in {"CFR", "CPT"}:
        return total_amount + insurance
    return total_amount


def reconcile_documents(data: dict[str, Any]) -> dict[str, Any]:
    docs = data.get("documents", {})
    inv = docs.get("commercial_invoice", {})
    pl = docs.get("packing_list", {})
    bl = docs.get("bill_of_lading", {})
    co = docs.get("certificate_of_origin", {})
    items = data.get("items", [])

    findings: list[dict[str, str]] = []

    def add_finding(level: str, code: str, message: str) -> None:
        findings.append({"level": level, "code": code, "message": message})

    # 1. Kiem tra so kien (Packages)
    pl_pkg = int(pl.get("total_packages", 0))
    bl_pkg = int(bl.get("total_packages", 0))
    pl_unit = str(pl.get("package_unit", "")).upper().strip()
    bl_unit = str(bl.get("package_unit", "")).upper().strip()

    if pl_pkg <= 0 or bl_pkg <= 0:
        add_finding("FAIL", "PKG_MISSING", "Thieu so luong kien tren Packing List hoac B/L.")
    elif pl_pkg != bl_pkg or (pl_unit and bl_unit and pl_unit != bl_unit):
        add_finding(
            "FAIL",
            "PKG_MISMATCH",
            f"Lech so kien: Packing List={pl_pkg} {pl_unit}, B/L={bl_pkg} {bl_unit}.",
        )
    else:
        add_finding(
            "PASS",
            "PKG_OK",
            f"Khop so kien giua Packing List va B/L: {pl_pkg} {pl_unit}.",
        )

    if co.get("present"):
        co_pkg = int(co.get("total_packages", 0))
        if co_pkg and co_pkg != pl_pkg:
            add_finding(
                "FAIL",
                "CO_PKG_MISMATCH",
                f"Lech so kien giua C/O ({co_pkg}) va Packing List ({pl_pkg}).",
            )

    # 2. Kiem tra trong luong (Gross Weight / Net Weight)
    pl_gw = float(pl.get("gross_weight_kg", 0.0))
    pl_nw = float(pl.get("net_weight_kg", 0.0))
    bl_gw = float(bl.get("gross_weight_kg", 0.0))

    if pl_gw < pl_nw:
        add_finding(
            "FAIL",
            "WEIGHT_LOGIC",
            f"Packing List bat hop ly: Gross Weight ({pl_gw} kg) < Net Weight ({pl_nw} kg).",
        )
    elif abs(pl_gw - bl_gw) > 0.01:
        add_finding(
            "FAIL",
            "GW_MISMATCH",
            f"Lech Gross Weight: Packing List={pl_gw} kg, B/L={bl_gw} kg.",
        )
    else:
        add_finding(
            "PASS",
            "WEIGHT_OK",
            f"Khop Gross Weight ({pl_gw} kg) va hop le Net Weight ({pl_nw} kg).",
        )

    if co.get("present"):
        co_gw = float(co.get("gross_weight_kg", 0.0))
        if co_gw and abs(co_gw - pl_gw) > 0.01:
            add_finding(
                "FAIL",
                "CO_GW_MISMATCH",
                f"Lech Gross Weight giua C/O ({co_gw} kg) va Packing List ({pl_gw} kg).",
            )

    # 3. Kiem tra Incoterms 2020 & cuoc phi B/L
    incoterm = str(data.get("incoterm", "")).upper().strip()
    inv_incoterm = str(inv.get("incoterm", "")).upper().strip()
    freight_term = str(bl.get("freight_term", "")).upper().strip()

    if incoterm not in SUPPORTED_INCOTERMS:
        add_finding("FAIL", "INCOTERM_UNSUPPORTED", f"Dieu kien Incoterms khong ho tro: {incoterm}.")
    elif inv_incoterm and inv_incoterm != incoterm:
        add_finding(
            "FAIL",
            "INCOTERM_MISMATCH",
            f"Lech Incoterms giua lo hang ({incoterm}) va Invoice ({inv_incoterm}).",
        )
    elif incoterm in PREPAID_INCOTERMS and "COLLECT" in freight_term:
        add_finding(
            "WARN",
            "FREIGHT_TERM_CONFLICT",
            f"Invoice theo {incoterm} nhung B/L ghi {freight_term}. Can kiem tra lai cuoc van tai.",
        )
    elif incoterm in COLLECT_INCOTERMS and "PREPAID" in freight_term:
        add_finding(
            "WARN",
            "FREIGHT_TERM_CONFLICT",
            f"Invoice theo {incoterm} nhung B/L ghi {freight_term}. Can kiem tra khoan cong cuoc.",
        )
    else:
        add_finding(
            "PASS",
            "INCOTERM_OK",
            f"Nhat quan Incoterms 2020 ({incoterm}) voi dieu kien cuoc B/L ({freight_term or 'N/A'}).",
        )

    # 4. Kiem tra dong hang: ma HS, trong luong, so kien, tinh thue
    fx = float(data.get("exchange_rate_vnd", 0.0))
    inv_total = float(inv.get("total_amount", 0.0))
    cif_total_foreign = compute_cif_foreign(data)
    cif_total_vnd = round(cif_total_foreign * fx)

    sum_item_pkg = 0
    sum_item_gw = 0.0
    sum_item_fob = 0.0
    total_mfn_duty = 0
    total_co_duty = 0
    total_excise_mfn = 0
    total_excise_co = 0
    total_vat_mfn = 0
    total_vat_co = 0

    co_present = bool(co.get("present"))
    co_form = str(co.get("form", "")).upper().strip()
    if co_present and co_form and co_form not in VALID_CO_FORMS:
        add_finding("WARN", "CO_FORM_UNKNOWN", f"Mau C/O chua nam trong danh muc pho bien: {co_form}.")

    if co_present:
        inv_ref = str(co.get("invoice_number_ref", "")).strip()
        if inv_ref and inv_ref != str(inv.get("number", "")).strip():
            add_finding(
                "FAIL",
                "CO_INV_REF_MISMATCH",
                f"So Invoice tham chieu tren C/O ({inv_ref}) khong khop Commercial Invoice ({inv.get('number')}).",
            )

    item_details: list[dict[str, Any]] = []
    for item in items:
        line_no = int(item.get("line_no", 0))
        hs = str(item.get("hs_code", "")).strip()
        co_hs = str(item.get("co_hs_code", "")).strip()
        pkg = int(item.get("packages", 0))
        gw = float(item.get("gross_weight_kg", 0.0))
        nw = float(item.get("net_weight_kg", 0.0))
        fob_val = float(item.get("fob_value_foreign", 0.0))

        sum_item_pkg += pkg
        sum_item_gw += gw
        sum_item_fob += fob_val

        if gw < nw:
            add_finding("FAIL", f"LINE_{line_no}_WEIGHT", f"Dong {line_no}: Gross Weight < Net Weight.")

        if co_present and co_hs:
            if hs[:6] != co_hs[:6]:
                add_finding(
                    "FAIL",
                    f"LINE_{line_no}_HS_MISMATCH",
                    f"Dong {line_no}: 6 so dau HS to khai ({hs[:6]}) khac HS tren C/O ({co_hs[:6]}).",
                )

        share = (fob_val / inv_total) if inv_total > 0 else 0.0
        line_cif_vnd = round(cif_total_vnd * share)

        mfn_rate = float(item.get("mfn_rate_pct", 0.0)) / 100.0
        co_rate = float(item.get("co_rate_pct", mfn_rate * 100.0)) / 100.0
        excise_rate = float(item.get("excise_rate_pct", 0.0)) / 100.0
        vat_rate = float(item.get("vat_rate_pct", 0.0)) / 100.0

        mfn_duty = round(line_cif_vnd * mfn_rate)
        co_duty = round(line_cif_vnd * co_rate) if co_present else mfn_duty

        excise_mfn = round((line_cif_vnd + mfn_duty) * excise_rate)
        excise_co = round((line_cif_vnd + co_duty) * excise_rate)

        vat_mfn = round((line_cif_vnd + mfn_duty + excise_mfn) * vat_rate)
        vat_co = round((line_cif_vnd + co_duty + excise_co) * vat_rate)

        total_mfn_duty += mfn_duty
        total_co_duty += co_duty
        total_excise_mfn += excise_mfn
        total_excise_co += excise_co
        total_vat_mfn += vat_mfn
        total_vat_co += vat_co

        item_details.append(
            {
                "line_no": line_no,
                "hs_code": hs,
                "co_hs_code": co_hs,
                "cif_vnd": line_cif_vnd,
                "mfn_duty_vnd": mfn_duty,
                "co_duty_vnd": co_duty,
                "excise_vnd": excise_co,
                "vat_vnd": vat_co,
                "duty_savings_vnd": mfn_duty - co_duty,
            }
        )

    if items:
        if sum_item_pkg != pl_pkg:
            add_finding(
                "FAIL",
                "ITEM_PKG_SUM",
                f"Tong so kien cac dong hang ({sum_item_pkg}) khac Packing List ({pl_pkg}).",
            )
        if abs(sum_item_gw - pl_gw) > 0.05:
            add_finding(
                "FAIL",
                "ITEM_GW_SUM",
                f"Tong Gross Weight cac dong hang ({sum_item_gw} kg) khac Packing List ({pl_gw} kg).",
            )
        if abs(sum_item_fob - inv_total) > 0.01:
            add_finding(
                "FAIL",
                "ITEM_VALUE_SUM",
                f"Tong tri gia cac dong hang ({sum_item_fob}) khac Commercial Invoice ({inv_total}).",
            )

    has_fail = any(f["level"] == "FAIL" for f in findings)
    has_warn = any(f["level"] == "WARN" for f in findings)
    status = "FAIL" if has_fail else ("WARN" if has_warn else "PASS")

    total_tax_mfn = total_mfn_duty + total_excise_mfn + total_vat_mfn
    total_tax_co = total_co_duty + total_excise_co + total_vat_co

    return {
        "shipment_id": data.get("shipment_id", ""),
        "importer": data.get("importer", {}),
        "status": status,
        "ready_for_vnaccs": not has_fail,
        "incoterm": incoterm,
        "exchange_rate_vnd": fx,
        "cif_foreign": round(cif_total_foreign, 2),
        "cif_vnd": cif_total_vnd,
        "tax_summary": {
            "mfn_import_duty_vnd": total_mfn_duty,
            "co_import_duty_vnd": total_co_duty,
            "excise_tax_vnd": total_excise_co,
            "vat_tax_vnd": total_vat_co,
            "total_tax_without_co_vnd": total_tax_mfn,
            "total_tax_with_co_vnd": total_tax_co,
            "total_savings_with_co_vnd": total_tax_mfn - total_tax_co,
        },
        "items": item_details,
        "findings": findings,
    }


def print_report(res: dict[str, Any]) -> None:
    imp = res.get("importer", {})
    tax = res["tax_summary"]
    print("=" * 72)
    print(f"BAO CAO DOI SOAT HO SO HAI QUAN VNACCS/VCIS - {res['shipment_id']}")
    print(f"Doanh nghiep: {imp.get('company_name', 'N/A')} (MST: {imp.get('tax_code', 'N/A')})")
    print(f"Trang thai tong hop: {res['status']} | San sang truyen VNACCS: {'CO' if res['ready_for_vnaccs'] else 'KHONG'}")
    print("-" * 72)
    print("KET QUA DOI SOAT CHUNG TU:")
    for f in res["findings"]:
        print(f"  [{f['level']}] ({f['code']}) {f['message']}")
    print("-" * 72)
    print("TONG HOP TRI GIA & NGHIA VU THUE (VND):")
    print(f"  Dieu kien Incoterms 2020 : {res['incoterm']}")
    print(f"  Ty gia tinh thue         : {res['exchange_rate_vnd']:,.0f} VND")
    print(f"  Tri gia CIF ngoai te     : {res['cif_foreign']:,.2f}")
    print(f"  Tri gia tinh thue CIF    : {res['cif_vnd']:,} VND")
    print(f"  Thue NK (theo MFN)       : {tax['mfn_import_duty_vnd']:,} VND")
    print(f"  Thue NK (theo C/O)       : {tax['co_import_duty_vnd']:,} VND")
    print(f"  Thue TTDB                : {tax['excise_tax_vnd']:,} VND")
    print(f"  Thue GTGT (VAT)          : {tax['vat_tax_vnd']:,} VND")
    print(f"  Tong thue neu khong C/O  : {tax['total_tax_without_co_vnd']:,} VND")
    print(f"  Tong thue khi co C/O     : {tax['total_tax_with_co_vnd']:,} VND")
    print(f"  Tiet kiem thue nho C/O   : {tax['total_savings_with_co_vnd']:,} VND")
    print("=" * 72)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Doi soat cheo chung tu XNK truoc khi truyen to khai VNACCS/VCIS."
    )
    parser.add_argument(
        "input",
        nargs="?",
        help="Duong dan file JSON ho so lo hang (vi du: templates/sample-import-shipment.json).",
    )
    parser.add_argument("--input", dest="input_flag", help="Duong dan file JSON ho so lo hang.")
    parser.add_argument("--json", action="store_true", help="Xuat ket qua dinh dang JSON.")
    args = parser.parse_args()

    target = args.input_flag or args.input
    if not target:
        parser.print_help()
        return 1

    path = Path(target)
    if not path.is_file():
        print(f"Loi: Khong tim thay file '{path}'.", file=sys.stderr)
        return 1

    data = load_shipment(path)
    result = reconcile_documents(data)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_report(result)

    return 0 if result["ready_for_vnaccs"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
