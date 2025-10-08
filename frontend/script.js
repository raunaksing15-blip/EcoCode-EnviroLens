document.getElementById('analyze-button').addEventListener('click', async () => {
    const imageUpload = document.getElementById('image-upload');
    const analysisResult = document.getElementById('analysis-result');

    if (imageUpload.files.length === 0) {
        analysisResult.textContent = 'Please select an image first.';
        return;
    }

    const image = imageUpload.files[0];
    const formData = new FormData();
    formData.append('image', image);

    analysisResult.textContent = 'Analyzing...';

    try {
        const response = await fetch('http://localhost:8081/analyze', {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            const data = await response.json();
            const analysisId = data.analysis_id;

            // Now, get the analysis from the backend
            const analysisResponse = await fetch(`http://localhost:8081/analysis/${analysisId}`);
            if (analysisResponse.ok) {
                const analysisData = await analysisResponse.json();
                analysisResult.textContent = analysisData.analysis;
            } else {
                analysisResult.textContent = `Error getting analysis: ${analysisResponse.statusText}`;
            }
        } else {
            analysisResult.textContent = `Error uploading image: ${response.statusText}`;
        }
    } catch (error) {
        analysisResult.textContent = `An error occurred: ${error.message}`;
    }
});
