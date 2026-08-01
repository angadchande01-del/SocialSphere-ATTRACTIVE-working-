document.getElementById("loginForm").addEventListener("submit", async function(e){

    e.preventDefault();

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    const response = await fetch("/login",{
        method:"POST",
        headers:{
            "Content-Type":"application/json"
        },
        body:JSON.stringify({
            email:email,
            password:password
        })
    });

    const data = await response.json();

    if(response.ok){
        document.getElementById("message").innerHTML="Login Successful";

        // Go to feed page
        window.location.href="/feed.html";
    }
    else{
        document.getElementById("message").innerHTML=data.detail;
    }

});