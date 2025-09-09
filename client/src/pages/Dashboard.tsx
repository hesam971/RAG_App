import { useState } from "react";
import { useNavigate } from "react-router";

function Dashboard({setToken}) {
  const [file, setFile] = useState<File | null>(null)
  const [userText, setUserText] = useState("")
  const [answer, setanswer] = useState("")
  const [sources, setSources] = useState("")
  const navigate = useNavigate()

  const sendQuery = () => {
    // should be use FromData to send data like pdf
    const formData = new FormData();
    if (file) {
      formData.append("file", file);
    }
    formData.append("text", userText);

    const response = fetch("http://127.0.0.1:5000/userQuestion", {
      method: "POST",
      body: formData,
    })
      .then((res) => res.json());
      response.then((res) => {
        if(res.answer){
          setanswer(res.answer)
          setSources(res.sources)
          console.log(res)
        }else{
          console.log(res)
        }
      })
  };

  const sendUserText = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if(e.key === "Enter"){
      sendQuery()
    }
  }

  const leavePage = () => {
    localStorage.removeItem("access_token")
    setToken(false)
    navigate("/")
  }

  return (
    <>
      <h4>Dashboard</h4>
      <input type="file" name="file" accept=".pdf, image/png, image/jpeg, .docx" onChange={(e) => setFile(e.target.files? e.target.files[0] : null)}/>
      <input type="text" name="text" onChange={(e) => setUserText(e.target.value)} onKeyDown={sendUserText}/>
      <button onClick={sendQuery}>send</button>
      <div>
        {answer && answer}
        {sources && sources}
      </div>
      <div>
        <button onClick={leavePage}>logout</button>
      </div>
    </>
  )
}

export default Dashboard