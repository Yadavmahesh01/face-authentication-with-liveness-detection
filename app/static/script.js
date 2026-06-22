async function login() {

    const employee_id =
        document.getElementById(
            "employee_id"
        ).value;

    const password =
        document.getElementById(
            "password"
        ).value;

    const response =
        await fetch(
            "/api/user/login",
            {
                method: "POST",
                headers: {
                    "Content-Type":
                    "application/json"
                },
                body: JSON.stringify({
                    employee_id,
                    password
                })
            }
        );

    const data =
        await response.json();

    console.log(data);

    if (data.success) {

        localStorage.setItem(
            "token",
            data.token
        );

        window.location.href =
            "/enroll";
    }
    else {

        alert(
            data.message
        );
    }
}