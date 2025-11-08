document.addEventListener('DOMContentLoaded', function() {
    // Detection page functionality
    if (document.getElementById('video')) {
        const video = document.getElementById('video');
        const canvas = document.getElementById('canvas');
        const stateElement = document.getElementById('state');
        const confidenceElement = document.getElementById('confidence');
        const confidenceBar = document.getElementById('confidence-bar');
        const alertElement = document.getElementById('alert');
        const alertCountElement = document.getElementById('alert-count');
        const drowsyCountElement = document.getElementById('drowsy-count');
        const sessionTimeElement = document.getElementById('session-time');

        let alertCount = 0;
        let drowsyCount = 0;
        let sessionStart = Date.now();

        let stream;

        // Access webcam
        navigator.mediaDevices.getUserMedia({ video: true })
            .then(function(mediaStream) {
                stream = mediaStream;
                video.srcObject = mediaStream;
                video.play();
                startDetection();
            })
            .catch(function(err) {
                console.error('Error accessing webcam:', err);
                stateElement.textContent = 'Error: Cannot access webcam';
            });

        function startDetection() {
            setInterval(function() {
                if (video.readyState === video.HAVE_ENOUGH_DATA) {
                    canvas.width = video.videoWidth;
                    canvas.height = video.videoHeight;
                    const ctx = canvas.getContext('2d');
                    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

                    const imageData = canvas.toDataURL('image/jpeg', 0.8);

                    fetch('/predict', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ image: imageData }),
                    })
                    .then(response => response.json())
                    .then(data => {
                        if (data.error) {
                            console.error('Prediction error:', data.error);
                            return;
                        }

                        const state = data.state;
                        const confidence = data.confidence;

                        stateElement.textContent = state;
                        confidenceElement.textContent = (confidence * 100).toFixed(2) + '%';
                        confidenceBar.style.width = (confidence * 100) + '%';

                        // Update counters
                        if (state === 'Alert') {
                            alertCount++;
                            alertCountElement.textContent = alertCount;
                        } else if (state === 'Drowsy') {
                            drowsyCount++;
                            drowsyCountElement.textContent = drowsyCount;
                        }

                        // Update session time
                        const elapsed = Math.floor((Date.now() - sessionStart) / 1000);
                        const minutes = Math.floor(elapsed / 60);
                        const seconds = elapsed % 60;
                        sessionTimeElement.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;

                        if (state === 'Drowsy') {
                            alertElement.style.display = 'block';
                            // Play a beep sound using Web Audio API
                            try {
                                const audioContext = new (window.AudioContext || window.webkitAudioContext)();
                                const oscillator = audioContext.createOscillator();
                                const gainNode = audioContext.createGain();

                                oscillator.connect(gainNode);
                                gainNode.connect(audioContext.destination);

                                oscillator.frequency.setValueAtTime(800, audioContext.currentTime);
                                oscillator.type = 'square';

                                gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
                                gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);

                                oscillator.start(audioContext.currentTime);
                                oscillator.stop(audioContext.currentTime + 0.5);
                            } catch (e) {
                                console.log('Audio play failed:', e);
                            }
                        } else {
                            alertElement.style.display = 'none';
                        }
                    })
                    .catch(error => {
                        console.error('Error:', error);
                    });
                }
            }, 1000); // Check every second
        }
    }

    // History page functionality
    if (document.getElementById('history-table')) {
        function loadHistory() {
            fetch('/history_data')
                .then(response => response.json())
                .then(data => {
                    const tbody = document.getElementById('history-body');
                    tbody.innerHTML = '';

                    const totalDetections = data.length;
                    const alertCount = data.filter(item => item.state === 'Alert').length;
                    const drowsyCount = data.filter(item => item.state === 'Drowsy').length;

                    document.getElementById('total-detections').textContent = totalDetections;
                    document.getElementById('alert-percentage').textContent = totalDetections > 0 ? ((alertCount / totalDetections) * 100).toFixed(1) + '%' : '0%';
                    document.getElementById('drowsy-percentage').textContent = totalDetections > 0 ? ((drowsyCount / totalDetections) * 100).toFixed(1) + '%' : '0%';

                    data.forEach(item => {
                        const row = document.createElement('tr');
                        row.innerHTML = `
                            <td>${item.timestamp}</td>
                            <td>${item.state}</td>
                            <td>${(item.confidence * 100).toFixed(2)}%</td>
                        `;
                        tbody.appendChild(row);
                    });
                })
                .catch(error => {
                    console.error('Error loading history:', error);
                });
        }

        loadHistory();

        // Refresh button
        document.getElementById('refresh-btn').addEventListener('click', loadHistory);

        // Clear history button
        document.getElementById('clear-btn').addEventListener('click', function() {
            if (confirm('Are you sure you want to clear all history?')) {
                fetch('/clear_history', { method: 'POST' })
                    .then(response => response.json())
                    .then(data => {
                        if (data.success) {
                            loadHistory();
                        } else {
                            alert('Error clearing history');
                        }
                    })
                    .catch(error => {
                        console.error('Error clearing history:', error);
                    });
            }
        });
    }
});
