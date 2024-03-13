// static/inbox.js

function filterMessages(username) {
    window.location.href = "/filter_messages/" + username;
}

function filterMessages2(username) {
    window.location.href = "/filter_messages2/" + username;
}

function onSubmit(token) {
     document.getElementById("login-form").submit();
}

