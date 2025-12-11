function updateValue(slider) {
    slider.nextElementSibling.textContent = slider.value;
}

function applyEdit(action, params = {}) {
    const form = document.createElement("form");
    form.method = "POST";
    form.innerHTML = `<input type="hidden" name="action" value="${action}">`;

    for (let key in params) {
        const inp = document.createElement("input");
        inp.type = "hidden";
        inp.name = key;
        inp.value = params[key];
        form.appendChild(inp);
    }

    document.body.appendChild(form);
    document.getElementById("loader").classList.remove("hidden");
    form.submit();
}

function resizeImage() {
    applyEdit("resize", {
        width: document.getElementById("resize_w").value,
        height: document.getElementById("resize_h").value
    });
}

function cropImage() {
    applyEdit("crop", {
        x: document.getElementById("crop_x").value,
        y: document.getElementById("crop_y").value,
        w: document.getElementById("crop_w").value,
        h: document.getElementById("crop_h").value,
    });
}

function addText() {
    applyEdit("add_text", {
        text: document.getElementById("text_input").value,
        x: document.getElementById("text_x").value,
        y: document.getElementById("text_y").value,
        size: document.getElementById("text_size").value,
        color: document.getElementById("text_color").value
    });
}
