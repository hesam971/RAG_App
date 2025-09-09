import React, { useState } from 'react'
import '../App.css'
import { NavLink, useNavigate } from "react-router";


function Register() {
    let navigate = useNavigate();
    const [username, setUsername] = useState("")
    const [lastname, setLastname] = useState("")
    const [email, setEmail] = useState("")
    const [password, setPassword] = useState("")
    const [error, setError] = useState("")

    const userInformation = (e: React.FormEvent<HTMLFormElement>) => {
        e.preventDefault()
        if(!username || !lastname || !email || !password){
            setError("please fill the inputs")
        }else{
            const registerData = {username, lastname, email, password}
            const response = fetch("http://127.0.0.1:5000/register", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                  },
                body: JSON.stringify(registerData)
            })
            response.then(res => res.json()).then((res) => {
                if(res.status == 403){
                  setError(res.message)
                }else{
                  console.log(res)
                  navigate("/login")
                }
              })
        }
    }


  return (
    <>
        <form action="" onSubmit={userInformation}>
            {error? error: null}
            <label htmlFor="username"> username:
                <input type="text" name='username' onChange={(e) => setUsername(e.target.value)} />
            </label>

            <label htmlFor="lastname"> lastname: 
                <input type="text" name='lastname' onChange={(e) => setLastname(e.target.value)} />
            </label>

            <label htmlFor="email"> email:
                <input type="email" name='email' onChange={(e) => setEmail(e.target.value)} />
            </label>

            <label htmlFor="passowrd"> password:
                <input type="password" name='password' onChange={(e) => setPassword(e.target.value)} />
            </label>

            <button>Register</button>
            <NavLink to="/login">Already signup?</NavLink>
        </form>
    </>
  )
}

export default Register