import { useState } from "react";
import React from 'react'
import { NavLink, useNavigate } from "react-router";

function Login({setToken}) {
  const navigate = useNavigate()
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState("")

  const userLoginInfo = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    if(!email || !password){
        setError("please fill the inputs")
    }else{
        const registerData = {email, password}
        const response = fetch("http://127.0.0.1:5000/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
              },
            body: JSON.stringify(registerData)
        })
        response.then(res => res.json()).then((res) => {
          if(res.status === 403){
            setError(res.message)
          }else if(res.status === 401){
            setError(res.message)
          }else{
            console.log(res.access_token)
            localStorage.setItem("access_token", res.access_token)
            setToken(true)
            navigate("/dashboard")
          }
        })
    }
}

  return (
    <>        
        <form action="" onSubmit={userLoginInfo}>
          {error? error: null}
          <label htmlFor="email"> email:
              <input type="email" name='email' onChange={(e) => setEmail(e.target.value)} />
          </label>

          <label htmlFor="passowrd"> password:
              <input type="password" name='password' onChange={(e) => setPassword(e.target.value)} />
          </label>

          <button>login</button>
          <NavLink to="/">Signup</NavLink>
        </form>
    </>
  )
}

export default Login