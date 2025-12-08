const form = document.getElementById("genForm");
const loader = document.getElementById("loader");
const result = document.getElementById("result");

form.onsubmit = async (e) => {
    e.preventDefault();

    loader.style.display = "block";
    result.style.display = "none";

    const fd = new FormData();
    fd.append("prompt", document.getElementById("prompt").value);
    fd.append("img1", document.getElementById("img1").value);
    fd.append("img2", document.getElementById("img2").value);
    fd.append("img3", document.getElementById("img3").value);

    const res = await fetch("http://127.0.0.1:8000/generate", {
        method: "POST",
        body: fd
    });

    const data = await res.json();

    loader.style.display = "none";

    if (data.image) {
        result.src = "data:image/png;base64," + data.image;
        result.style.display = "block";
    } else {
        alert("Generation failed");
    }
};