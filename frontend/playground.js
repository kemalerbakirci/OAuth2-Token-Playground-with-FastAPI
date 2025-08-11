/**
 * OAuth2 Token Playground - Frontend JavaScript
 * Handles token generation and endpoint testing
 */

class TokenPlayground {
    constructor() {
        this.currentToken = null;
        this.tokenExpiry = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.updateTokenDisplay();
        this.updateEndpointButtons();
    }

    bindEvents() {
        // Token form submission
        document.getElementById('tokenForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.requestToken();
        });

        // Endpoint test buttons
        document.querySelectorAll('.btn-endpoint').forEach(button => {
            button.addEventListener('click', (e) => {
                const endpoint = e.target.getAttribute('data-endpoint');
                const method = e.target.getAttribute('data-method');
                const requiredScope = e.target.getAttribute('data-scope');
                this.testEndpoint(endpoint, method, requiredScope);
            });
        });

        // Auto-refresh token display every 30 seconds
        setInterval(() => {
            this.updateTokenDisplay();
            this.updateEndpointButtons();
        }, 30000);
    }

    async requestToken() {
        const form = document.getElementById('tokenForm');
        const formData = new FormData(form);
        
        // Get selected scopes
        const selectedScopes = Array.from(form.querySelectorAll('input[name="scopes"]:checked'))
            .map(input => input.value);

        const requestData = {
            username: formData.get('username'),
            password: formData.get('password'),
            scopes: selectedScopes,
            ttl_minutes: parseInt(formData.get('ttl')) || 15
        };

        try {
            this.showLoading('tokenDisplay');
            
            const response = await fetch('/token/custom', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(requestData)
            });

            const data = await response.json();

            if (response.ok) {
                this.currentToken = data.access_token;
                this.tokenExpiry = new Date(Date.now() + (data.expires_in * 1000));
                this.showTokenSuccess(data);
            } else {
                this.showTokenError(data.detail || 'Authentication failed');
            }
        } catch (error) {
            this.showTokenError('Network error: ' + error.message);
        }

        this.updateEndpointButtons();
    }

    async testEndpoint(endpoint, method, requiredScope) {
        if (!this.currentToken) {
            this.showEndpointError('No token available. Please generate a token first.');
            return;
        }

        if (this.isTokenExpired()) {
            this.showEndpointError('Token has expired. Please generate a new token.');
            return;
        }

        try {
            this.showLoading('endpointDisplay');
            
            const response = await fetch(endpoint, {
                method: method,
                headers: {
                    'Authorization': `Bearer ${this.currentToken}`,
                    'Content-Type': 'application/json'
                }
            });

            const data = await response.json();

            if (response.ok) {
                this.showEndpointSuccess(endpoint, method, data);
            } else {
                this.showEndpointError(`${response.status}: ${data.detail || 'Request failed'}`, endpoint, method);
            }
        } catch (error) {
            this.showEndpointError('Network error: ' + error.message, endpoint, method);
        }
    }

    showTokenSuccess(data) {
        const display = document.getElementById('tokenDisplay');
        
        // Decode JWT payload for display (basic decoding, not verification)
        const payload = this.decodeJWTPayload(data.access_token);
        
        display.innerHTML = `
            <div class="success">
                <h4>✅ Token Generated Successfully!</h4>
                <div class="token-info">
                    <div class="token-meta">
                        <p><strong>Token Type:</strong> ${data.token_type}</p>
                        <p><strong>Expires In:</strong> ${data.expires_in} seconds (${Math.round(data.expires_in/60)} minutes)</p>
                        <p><strong>Scopes:</strong> ${data.scope || 'none'}</p>
                        <p><strong>Expires At:</strong> ${this.tokenExpiry.toLocaleString()}</p>
                    </div>
                    <div class="token-value">
                        <label>JWT Token:</label>
                        <textarea readonly class="token-textarea">${data.access_token}</textarea>
                        <button class="btn btn-small" onclick="navigator.clipboard.writeText('${data.access_token}')">Copy Token</button>
                    </div>
                    ${payload ? `
                    <div class="token-payload">
                        <label>Decoded Payload:</label>
                        <pre class="payload-display">${JSON.stringify(payload, null, 2)}</pre>
                    </div>
                    ` : ''}
                </div>
            </div>
        `;
    }

    showTokenError(error) {
        const display = document.getElementById('tokenDisplay');
        display.innerHTML = `
            <div class="error">
                <h4>❌ Authentication Failed</h4>
                <p>${error}</p>
                <small>Check your credentials and try again.</small>
            </div>
        `;
    }

    showEndpointSuccess(endpoint, method, data) {
        const display = document.getElementById('endpointDisplay');
        display.innerHTML = `
            <div class="success">
                <h4>✅ ${method} ${endpoint} - Success!</h4>
                <div class="response-data">
                    <pre class="response-json">${JSON.stringify(data, null, 2)}</pre>
                </div>
                <small class="timestamp">Response received at: ${new Date().toLocaleString()}</small>
            </div>
        `;
    }

    showEndpointError(error, endpoint = '', method = '') {
        const display = document.getElementById('endpointDisplay');
        const title = endpoint ? `❌ ${method} ${endpoint} - Failed` : '❌ Request Failed';
        display.innerHTML = `
            <div class="error">
                <h4>${title}</h4>
                <p>${error}</p>
                <small class="timestamp">Error occurred at: ${new Date().toLocaleString()}</small>
            </div>
        `;
    }

    showLoading(elementId) {
        const display = document.getElementById(elementId);
        display.innerHTML = `
            <div class="loading">
                <div class="spinner"></div>
                <p>Processing...</p>
            </div>
        `;
    }

    updateTokenDisplay() {
        if (!this.currentToken) return;

        const tokenDisplay = document.getElementById('tokenDisplay');
        const existingSuccess = tokenDisplay.querySelector('.success');
        
        if (existingSuccess) {
            const timeLeft = this.getTimeUntilExpiry();
            if (timeLeft <= 0) {
                // Token expired
                const expiredDiv = document.createElement('div');
                expiredDiv.className = 'warning';
                expiredDiv.innerHTML = `
                    <h4>⚠️ Token Expired</h4>
                    <p>Your token expired at ${this.tokenExpiry.toLocaleString()}</p>
                    <p>Please generate a new token to continue testing.</p>
                `;
                existingSuccess.replaceWith(expiredDiv);
                this.currentToken = null;
            } else {
                // Update countdown
                const metaSection = existingSuccess.querySelector('.token-meta');
                if (metaSection) {
                    const expiryInfo = metaSection.querySelector('p:nth-child(4)');
                    if (expiryInfo) {
                        expiryInfo.innerHTML = `<strong>Expires In:</strong> ${Math.ceil(timeLeft/1000)} seconds`;
                    }
                }
            }
        }
    }

    updateEndpointButtons() {
        const buttons = document.querySelectorAll('.btn-endpoint');
        const hasValidToken = this.currentToken && !this.isTokenExpired();
        
        buttons.forEach(button => {
            button.disabled = !hasValidToken;
            if (!hasValidToken) {
                button.classList.add('disabled');
            } else {
                button.classList.remove('disabled');
            }
        });
    }

    isTokenExpired() {
        return this.tokenExpiry && new Date() >= this.tokenExpiry;
    }

    getTimeUntilExpiry() {
        if (!this.tokenExpiry) return 0;
        return this.tokenExpiry.getTime() - Date.now();
    }

    decodeJWTPayload(token) {
        try {
            const base64Url = token.split('.')[1];
            const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
            const jsonPayload = decodeURIComponent(atob(base64).split('').map(function(c) {
                return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
            }).join(''));
            
            const payload = JSON.parse(jsonPayload);
            
            // Convert timestamps to readable dates
            if (payload.exp) {
                payload.exp_readable = new Date(payload.exp * 1000).toLocaleString();
            }
            if (payload.iat) {
                payload.iat_readable = new Date(payload.iat * 1000).toLocaleString();
            }
            
            return payload;
        } catch (e) {
            console.error('Error decoding JWT:', e);
            return null;
        }
    }
}

// Utility functions for demo
function selectAllScopes() {
    document.querySelectorAll('input[name="scopes"]').forEach(input => {
        input.checked = true;
    });
}

function clearAllScopes() {
    document.querySelectorAll('input[name="scopes"]').forEach(input => {
        input.checked = false;
    });
}

function fillDemoUser(username, password) {
    document.getElementById('username').value = username;
    document.getElementById('password').value = password;
}

// Initialize the playground when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    new TokenPlayground();
    
    // Add quick-fill buttons for demo users
    document.querySelectorAll('.user-card').forEach(card => {
        const username = card.querySelector('h4').textContent;
        const password = card.querySelector('p').textContent.split(': ')[1];
        
        card.style.cursor = 'pointer';
        card.title = 'Click to fill form with this user';
        card.addEventListener('click', () => {
            fillDemoUser(username, password);
        });
    });
});
