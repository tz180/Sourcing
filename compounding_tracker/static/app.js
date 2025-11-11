// DOM Elements
const predictionForm = document.getElementById('predictionForm');
const predictionsContainer = document.getElementById('predictionsContainer');
const formMessage = document.getElementById('formMessage');
const companyTypeRadios = document.getElementsByName('companyType');
const companyLabel = document.getElementById('companyLabel');
const companyIdentifier = document.getElementById('companyIdentifier');

// Event Listeners
document.addEventListener('DOMContentLoaded', () => {
    loadPredictions();
    setupFormListeners();
});

predictionForm.addEventListener('submit', handleFormSubmit);

// Setup form listeners
function setupFormListeners() {
    companyTypeRadios.forEach(radio => {
        radio.addEventListener('change', () => {
            if (radio.value === 'public') {
                companyLabel.textContent = 'Ticker Symbol (e.g., AMZN, TSLA)';
                companyIdentifier.placeholder = 'Enter ticker symbol';
            } else {
                companyLabel.textContent = 'Company Name';
                companyIdentifier.placeholder = 'Enter company name';
            }
        });
    });
}

// Handle form submission
async function handleFormSubmit(e) {
    e.preventDefault();

    const isPublic = document.querySelector('input[name="companyType"]:checked').value === 'public';
    const companyId = document.getElementById('companyIdentifier').value.trim().toUpperCase();
    const predictedValue = parseFloat(document.getElementById('predictedValue').value);
    const targetDate = document.getElementById('targetDate').value;
    const userName = document.getElementById('userName').value.trim();
    const notes = document.getElementById('notes').value.trim();

    // Validate ticker if public company
    if (isPublic) {
        const validationResult = await validateTicker(companyId);
        if (!validationResult.success) {
            showMessage(validationResult.error, 'error');
            return;
        }
    }

    try {
        const response = await fetch('/api/predictions', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                company_identifier: companyId,
                is_public: isPublic,
                predicted_valuation: predictedValue,
                target_date: targetDate,
                user_name: userName || null,
                notes: notes || null
            }),
        });

        const data = await response.json();

        if (data.success) {
            showMessage('Prediction added successfully!', 'success');
            predictionForm.reset();
            loadPredictions();
        } else {
            showMessage(data.error || 'Failed to add prediction', 'error');
        }
    } catch (error) {
        showMessage('Error: ' + error.message, 'error');
    }
}

// Validate ticker symbol
async function validateTicker(ticker) {
    try {
        const response = await fetch(`/api/validate-ticker/${ticker}`);
        const data = await response.json();
        return data;
    } catch (error) {
        return { success: false, error: 'Failed to validate ticker' };
    }
}

// Load all predictions
async function loadPredictions() {
    try {
        const response = await fetch('/api/predictions');
        const data = await response.json();

        if (data.success) {
            displayPredictions(data.predictions);
        } else {
            predictionsContainer.innerHTML = `<div class="error-message">Failed to load predictions: ${data.error}</div>`;
        }
    } catch (error) {
        predictionsContainer.innerHTML = `<div class="error-message">Error loading predictions: ${error.message}</div>`;
    }
}

// Display predictions
function displayPredictions(predictions) {
    if (predictions.length === 0) {
        predictionsContainer.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">📈</div>
                <h3>No predictions yet</h3>
                <p>Add your first prediction above to get started!</p>
            </div>
        `;
        return;
    }

    const predictionsHTML = predictions.map(prediction => {
        return createPredictionCard(prediction);
    }).join('');

    predictionsContainer.innerHTML = `<div class="predictions-grid">${predictionsHTML}</div>`;

    // Add delete button listeners
    predictions.forEach(prediction => {
        const deleteBtn = document.getElementById(`delete-${prediction.id}`);
        if (deleteBtn) {
            deleteBtn.addEventListener('click', () => deletePrediction(prediction.id));
        }
    });
}

// Create prediction card HTML
function createPredictionCard(prediction) {
    const predictionDate = new Date(prediction.prediction_date).toLocaleDateString();
    const targetDate = new Date(prediction.target_date).toLocaleDateString();
    const predictedValue = formatCurrency(prediction.predicted_valuation);

    let currentValueHTML = '';
    let progressHTML = '';

    if (prediction.is_public && !prediction.error) {
        const currentValue = formatCurrency(prediction.current_market_cap);
        const progress = prediction.progress_percentage;

        currentValueHTML = `
            <div class="detail-item">
                <span class="detail-label">Current Market Cap</span>
                <span class="detail-value">${currentValue}</span>
            </div>
            <div class="detail-item">
                <span class="detail-label">Current Price</span>
                <span class="detail-value">$${prediction.current_price?.toFixed(2) || 'N/A'}</span>
            </div>
        `;

        if (progress !== null) {
            const progressCapped = Math.min(progress, 100);
            const progressColor = progress >= 100 ? '#28a745' : '';

            progressHTML = `
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${progressCapped}%; ${progressColor ? 'background: ' + progressColor : ''}">
                        ${progress >= 10 ? progress.toFixed(1) + '%' : ''}
                    </div>
                </div>
                <div class="progress-text">
                    ${progress.toFixed(2)}% of predicted valuation
                    ${progress >= 100 ? ' - TARGET REACHED!' : ''}
                </div>
            `;
        }
    } else if (prediction.error) {
        currentValueHTML = `
            <div class="detail-item">
                <span class="detail-label">Status</span>
                <span class="detail-value" style="color: #dc3545;">Error fetching data</span>
            </div>
        `;
    } else {
        currentValueHTML = `
            <div class="detail-item">
                <span class="detail-label">Type</span>
                <span class="detail-value">Private Company</span>
            </div>
        `;
    }

    const notesHTML = prediction.notes ? `
        <div class="notes">
            <strong>Notes:</strong> ${escapeHtml(prediction.notes)}
        </div>
    ` : '';

    const userHTML = prediction.user_name ? `
        <div class="detail-item">
            <span class="detail-label">Predicted By</span>
            <span class="detail-value">${escapeHtml(prediction.user_name)}</span>
        </div>
    ` : '';

    return `
        <div class="prediction-card">
            <div class="prediction-header">
                <div>
                    <div class="company-name">
                        ${escapeHtml(prediction.company_name || prediction.company_identifier)}
                        ${prediction.is_public ? `<span class="ticker">(${prediction.company_identifier})</span>` : ''}
                    </div>
                </div>
                <button class="delete-btn" id="delete-${prediction.id}">Delete</button>
            </div>

            <div class="prediction-details">
                <div class="detail-item">
                    <span class="detail-label">Predicted Value</span>
                    <span class="detail-value">${predictedValue}</span>
                </div>
                ${currentValueHTML}
                <div class="detail-item">
                    <span class="detail-label">Target Date</span>
                    <span class="detail-value">${targetDate}</span>
                </div>
                <div class="detail-item">
                    <span class="detail-label">Prediction Made</span>
                    <span class="detail-value">${predictionDate}</span>
                </div>
                ${userHTML}
            </div>

            ${progressHTML}
            ${notesHTML}
        </div>
    `;
}

// Delete prediction
async function deletePrediction(id) {
    if (!confirm('Are you sure you want to delete this prediction?')) {
        return;
    }

    try {
        const response = await fetch(`/api/predictions/${id}`, {
            method: 'DELETE',
        });

        const data = await response.json();

        if (data.success) {
            loadPredictions();
        } else {
            alert('Failed to delete prediction: ' + data.error);
        }
    } catch (error) {
        alert('Error deleting prediction: ' + error.message);
    }
}

// Utility Functions
function formatCurrency(value) {
    if (value === null || value === undefined) return 'N/A';

    if (value >= 1e12) {
        return '$' + (value / 1e12).toFixed(2) + 'T';
    } else if (value >= 1e9) {
        return '$' + (value / 1e9).toFixed(2) + 'B';
    } else if (value >= 1e6) {
        return '$' + (value / 1e6).toFixed(2) + 'M';
    } else {
        return '$' + value.toLocaleString();
    }
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

function showMessage(message, type) {
    const className = type === 'error' ? 'error-message' : 'success-message';
    formMessage.innerHTML = `<div class="${className}">${message}</div>`;

    setTimeout(() => {
        formMessage.innerHTML = '';
    }, 5000);
}
