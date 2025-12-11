# filename: interfaces/web/controllers.py
import os
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, current_app, session, send_file
)
from werkzeug.utils import secure_filename

from domain.factory import ImageOperationFactory, OperationType
from application.services import ImageEditorService
from infrastructure.image_repository import ImageRepository
from config import ALLOWED_EXTENSIONS

web_blueprint = Blueprint("web", __name__)

_repo = ImageRepository()
_factory = ImageOperationFactory()
_service = ImageEditorService(_repo, _factory)


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@web_blueprint.route("/", methods=["GET", "POST"])
def index():
    image_url = None
    image_id = session.get("image_id")

    # ----------------------------------------------
    # Persistent UI STATE (stored in session)
    # ----------------------------------------------
    if "ui" not in session:
        session["ui"] = {
            "brightness": 1.0,
            "contrast": 1.0,
            "sharpness": 1.0,
            "saturation": 1.0,
            "hue": 0,
        }

    ui_values = session["ui"]

    # ----------------------------------------------
    # POST HANDLING
    # ----------------------------------------------
    if request.method == "POST":
        action = request.form.get("action", "").strip()

        # ---------------- UPLOAD ----------------
        if action == "upload":
            file = request.files.get("image")
            if not file or file.filename == "":
                flash("No file selected", "error")
                return redirect(url_for("web.index"))

            if not _allowed_file(file.filename):
                flash("Invalid file type", "error")
                return redirect(url_for("web.index"))

            filename = secure_filename(file.filename)
            upload_folder = current_app.config["UPLOAD_FOLDER"]
            os.makedirs(upload_folder, exist_ok=True)
            save_path = os.path.join(upload_folder, filename)
            file.save(save_path)

            image_id = _repo.create(save_path)
            session["image_id"] = image_id
            return redirect(url_for("web.index"))

        # Editing requires an image
        if not image_id or image_id not in _repo.db:
            flash("Upload an image first", "error")
            return redirect(url_for("web.index"))

        # ---------------- UNDO ----------------
        if action == "undo":
            _service.undo(image_id)
            return redirect(url_for("web.index"))

        # ---------------- EXPORT ----------------
        if action == "export":
            export_path = _service.export(image_id)
            return send_file(export_path, as_attachment=True)
        
        # ----------------------------------------------------
        # OPERATION HANDLING + SESSION UI UPDATE
        # ----------------------------------------------------
        op_map = {}

        if action == "brightness":
            value = float(request.form.get("brightness_factor", 1.0))
            ui_values["brightness"] = value
            op_map[action] = (OperationType.BRIGHTNESS, {"factor": value})

        elif action == "contrast":
            value = float(request.form.get("contrast_factor", 1.0))
            ui_values["contrast"] = value
            op_map[action] = (OperationType.CONTRAST, {"factor": value})

        elif action == "sharpness":
            value = float(request.form.get("sharpness_factor", 1.0))
            ui_values["sharpness"] = value
            op_map[action] = (OperationType.SHARPNESS, {"factor": value})

        elif action == "saturation":
            value = float(request.form.get("saturation_factor", 1.0))
            ui_values["saturation"] = value
            op_map[action] = (OperationType.SATURATION, {"factor": value})

        elif action == "hue":
            value = float(request.form.get("hue_shift", 0))
            ui_values["hue"] = value
            op_map[action] = (OperationType.HUE, {"shift": value})

        # simple one-click ops
        elif action == "enhance":
            op_map[action] = (OperationType.ENHANCE, {})

        elif action == "mesh_removal":
            op_map[action] = (OperationType.MESH_REMOVAL, {})

        elif action == "background_removal":
            threshold = int(request.form.get("bg_threshold", 30))
            op_map[action] = (OperationType.BACKGROUND_REMOVAL, {"threshold": threshold})
        elif action == "rotate":
            angle = float(request.form.get("angle", 0))
            op_map[action] = (OperationType.ROTATE, {"angle": angle})

        else:
            flash("Unknown action", "error")
            return redirect(url_for("web.index"))

        # SAVE UI STATE BACK INTO SESSION
        session["ui"] = ui_values

        # Apply operation
        if action in op_map:
            op_type, params = op_map[action]
            _service.apply_operation(image_id, op_type, params)

        return redirect(url_for("web.index"))

    # ----------------------------------------------
    # GET → show image
    # ----------------------------------------------
    if image_id and image_id in _repo.db:
        rel = _repo.get_current(image_id)
        if rel.startswith("static/"):
            rel = rel[len("static/"):]
        image_url = url_for("static", filename=rel)

    return render_template("index.html", image_url=image_url, ui=ui_values)
