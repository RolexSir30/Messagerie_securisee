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

function checkPasswordStrength() {
    var strengthBar = document.getElementById('passwordStrength');
    var strongRegex = new RegExp("^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9])(?=.*[!@#$%^&*])(?=.{8,})");
    var mediumRegex = new RegExp("^(((?=.*[a-z])(?=.*[A-Z]))|((?=.*[a-z])(?=.*[0-9]))|((?=.*[A-Z])(?=.*[0-9])))(?=.{6,})");

    var password = document.getElementById('password').value;
    if (strongRegex.test(password)) {
        strengthBar.style.width = "100%";
        strengthBar.className = "progress-bar strong";
    } else if (mediumRegex.test(password)) {
        strengthBar.style.width = "50%";
        strengthBar.className = "progress-bar medium";
    } else {
        strengthBar.style.width = "25%";
        strengthBar.className = "progress-bar";
    }
}

function selectAllCheckboxes(source) {
    checkboxes = document.getElementsByName('message_ids');
    for(var i=0, n=checkboxes.length;i<n;i++) {
        checkboxes[i].checked = source.checked;
    }
}
