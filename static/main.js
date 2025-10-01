document.addEventListener('DOMContentLoaded', () => {
    // Get OAuth parameters from the URL and populate hidden form fields
    const params = new URLSearchParams(window.location.search);
    document.getElementById('client_id').value = params.get('client_id');
    document.getElementById('redirect_uri').value = params.get('redirect_uri');
    document.getElementById('state').value = params.get('state');
    document.getElementById('scope').value = params.get('scope');

    const form = document.getElementById('login-form');
    form.addEventListener('submit', async (event) => {
        event.preventDefault();

        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());

        // Send the login data to our new /login endpoint
        const response = await fetch('/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });

        if (response.ok) {
            const result = await response.json();
            // If login is successful, the server tells us where to redirect
            if (result.redirect_url) {
                window.location.href = result.redirect_url;
            }
        } else {
            alert('Login failed. Please try again.');
        }
    });
});