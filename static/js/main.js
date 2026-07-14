function setActionForm(action) {
    const form = document.getElementById("auth-form");

    if (action === "login") {
        form.action = form.dataset.loginUrl;
    } else if (action === "register") {
        form.action = form.dataset.registerUrl;
    }

    form.submit();
}

function showPassword(){
    const eye = document.getElementById('eye');
    const pwd = document.getElementById('password');
    if(pwd.type == 'password'){
        pwd.type = "text";
        eye.src = eye.dataset.eyeOff;
    }else{
        pwd.type = "password";
        eye.src = eye.dataset.eye;
    }
 }
