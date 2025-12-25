document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const canvas = document.getElementById('canvas');
    const saveNextBtn = document.getElementById('save-next-btn');
    const remainingCounter = document.getElementById('remaining-counter');
    const ctx = canvas.getContext('2d');

    let currentImage = null;
    let loadedImage = null;
    let isDrawing = false;
    let startX, startY, endX, endY;
    let originalWidth, originalHeight;

    dropZone.addEventListener('click', () => fileInput.click());
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });
    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        const files = e.dataTransfer.files;
        handleFiles(files);
    });
    fileInput.addEventListener('change', () => {
        handleFiles(fileInput.files);
    });

    function handleFiles(files) {
        const formData = new FormData();
        for (const file of files) {
            formData.append('files', file);
        }
        fetch('/upload', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            console.log(data.message);
            getNextImage();
        })
        .catch(error => console.error('Error uploading files:', error));
    }

    function displayImage(data) {
        if (data.next_image) {
            currentImage = data.next_image;
            originalWidth = data.width;
            originalHeight = data.height;
            remainingCounter.textContent = `${data.remaining} images remaining to label`;

            const img = new Image();
            img.src = `/raw_uploads/${currentImage}`;
            img.onload = () => {
                loadedImage = img;
                const aspectRatio = img.width / img.height;
                canvas.width = canvas.parentElement.clientWidth;
                canvas.height = canvas.width / aspectRatio;
                ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
            };
        } else {
            currentImage = null;
            loadedImage = null;
            remainingCounter.textContent = 'No images to label';
            ctx.clearRect(0, 0, canvas.width, canvas.height);
        }
    }

    function getNextImage() {
        fetch('/get-next-image')
            .then(response => response.json())
            .then(displayImage)
            .catch(error => console.error('Error fetching next image:', error));
    }

    canvas.addEventListener('mousedown', (e) => {
        if (!loadedImage) return;
        isDrawing = true;
        startX = e.offsetX;
        startY = e.offsetY;
    });

    canvas.addEventListener('mousemove', (e) => {
        if (!isDrawing || !loadedImage) return;

        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.drawImage(loadedImage, 0, 0, canvas.width, canvas.height);

        endX = e.offsetX;
        endY = e.offsetY;
        ctx.strokeStyle = 'red';
        ctx.lineWidth = 2;
        ctx.strokeRect(startX, startY, endX - startX, endY - startY);
    });

    canvas.addEventListener('mouseup', () => {
        isDrawing = false;
    });

    saveNextBtn.addEventListener('click', () => {
        if (!currentImage) {
            alert('No image to label.');
            return;
        }

        const scaleX = originalWidth / canvas.width;
        const scaleY = originalHeight / canvas.height;

        const rect = {
            x: Math.min(startX, endX) * scaleX,
            y: Math.min(startY, endY) * scaleY,
            w: Math.abs(endX - startX) * scaleX,
            h: Math.abs(endY - startY) * scaleY,
        };

        fetch('/save-label', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                filename: currentImage,
                x: rect.x,
                y: rect.y,
                w: rect.w,
                h: rect.h
            })
        })
        .then(response => response.json())
        .then(displayImage)
        .catch(error => console.error('Error saving label:', error));
    });

    getNextImage();
});
