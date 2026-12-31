from flask import Blueprint, jsonify, request
from services.zakat_penghasilan_service import ServiceError, ZakatPenghasilanService

zakat_bp = Blueprint("zakat_penghasilan", __name__, url_prefix="/api/zakat-penghasilan")


@zakat_bp.get("")
def list_zakat_penghasilan():
    tahun = request.args.get("tahun", type=int)
    bulan = request.args.get("bulan", type=int)

    items = ZakatPenghasilanService.list_items(tahun=tahun, bulan=bulan)
    return jsonify({
        "count": len(items),
        "data": [item.to_dict() for item in items],
    }), 200

@zakat_bp.get("/<int:item_id>")
def get_zakat_penghasilan(item_id: int):
    try:
        item = ZakatPenghasilanService.get_by_id(item_id)
        return jsonify({"data": item.to_dict()}), 200
    except ServiceError as err:
        return jsonify({"message": err.message}), err.status_code


@zakat_bp.post("")
def create_zakat_penghasilan():
    payload = request.get_json(silent=True)
    try:
        item = ZakatPenghasilanService.create_item(payload)
        return jsonify({
            "message": "Data berhasil dibuat",
            "data": item.to_dict(),
        }), 201
    except ServiceError as err:
        return jsonify({"message": err.message}), err.status_code


@zakat_bp.route("/<int:item_id>", methods=["PUT", "PATCH"])
def update_zakat_penghasilan(item_id: int):
    payload = request.get_json(silent=True)
    try:
        item = ZakatPenghasilanService.update_item(item_id, payload)
        return jsonify({
            "message": "Data berhasil diperbarui",
            "data": item.to_dict(),
        }), 200
    except ServiceError as err:
        return jsonify({"message": err.message}), err.status_code


@zakat_bp.delete("/<int:item_id>")
def delete_zakat_penghasilan(item_id: int):
    try:
        deleted_id = ZakatPenghasilanService.delete_item(item_id)
        return jsonify({
            "message": "Data berhasil dihapus",
            "data": {"id": deleted_id},
        }), 200
    except ServiceError as err:
        return jsonify({"message": err.message}), err.status_code