from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_bcrypt import Bcrypt
import boto3
from boto3.dynamodb.conditions import Key
from flask_jwt_extended import create_access_token, JWTManager
from pypdf import PdfReader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client import QdrantClient, models
from langchain_openai import ChatOpenAI
from docx import Document
import io
import base64
from langchain_core.prompts import ChatPromptTemplate
import uuid
import json

# python, app configuration
app = Flask(__name__)
# password encryption
bcrypt = Bcrypt(app)
cors = CORS(app, origins=["http://localhost:5173"])

# ollama configuration
llm = ChatOpenAI(
    model="llama3.1-8b-chinese-chat",
    base_url="",
    api_key="none",
    temperature=0.1
)

# Setup the Flask-JWT-Extended extension
app.config["JWT_SECRET_KEY"] = ""
jwt = JWTManager(app)

# Get the service resource.
dynamodb = boto3.resource('')
table = dynamodb.Table('')

# using hugging face for embedding text
embeddings_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")

# Qdrant configuration
client = QdrantClient(url="http://localhost:6333")

if not client.collection_exists("RAG_Embedding"):
    client.create_collection(
        collection_name="RAG_Embedding",
        # each embedding model_name has different size, for hugging face size= 768
        vectors_config=models.VectorParams(size=768, distance=models.Distance.COSINE),
    )
else:
    print("collection is already exist!")

@app.route("/register", methods=["POST"])
def register_user():
    # if user send as JSON.Stringfy({}), then we can use request.json, if not
    # we should use request.form
    data = request.json
    username = data.get("username")
    lastname = data.get("lastname")
    email = data.get("email")
    hashed_password = bcrypt.generate_password_hash(data.get("password")).decode('utf-8')

    # check for existing email!
    response = table.get_item(
        Key={'email': email}
    )
    # if we sure that we have item
    # item = response['Item']

    # if we want to check the value is there or not
    item = response.get('Item')
    if item:
        return {"message": "this email is already exist", "status": 403}, 403
    else:
        table.put_item(
            Item={
                'username': username,
                'lastname': lastname,
                'email': email,
                'password': hashed_password
            }
        )
        return {"message": "user signed up successfully"}, 201


@app.route("/login", methods=["POST"])
def login_user():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    # check for existing email
    response = table.query(
        KeyConditionExpression=Key('email').eq(email)
    )
    items = response['Items']

    if len(items) == 0:
        return {"message": "email is not exist", "status": 403}, 403
    else:
        is_valid = bcrypt.check_password_hash(items[0].get("password"), password)
        if not is_valid:
            return {"message": "password is wrong", "status": 401}, 401
        else:
            access_token = create_access_token(identity=email)
            return {"message": "user can login successfully", "access_token": access_token}, 201


@app.route("/userQuestion", methods=["POST"])
def user_question():
    file = request.files.get("file")
    check_format_pdf = (str(file.filename).endswith(".pdf"))
    check_format_pic = (str(file.filename).endswith(".png"))
    check_format_word = (str(file.filename).endswith(".docx"))
    data = request.form

    pdf_pages = ""
    if check_format_pdf:
        reader = PdfReader(file.stream)
        for page in reader.pages:
            pdf_pages += page.extract_text() + "\n"

    if check_format_word:
        in_memory_file = io.BytesIO(file.read())
        doc = Document(in_memory_file)
        pdf_pages = "\n".join([para.text for para in doc.paragraphs])

    if check_format_pic:
        img_bytes = file.read()
        b64_img = base64.b64encode(img_bytes).decode("utf-8")
        embedded_query_pic = embeddings_model.embed_query(b64_img)
        client.upsert(
            collection_name="RAG_Embedding",
            points=[
                models.PointStruct(
                    id=str(uuid.uuid1()),
                    payload={"guide_text": check_format_pic},
                    vector=embedded_query_pic,
                ),
            ],
        )

    # split and embed
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=40)
    texts = text_splitter.split_text(pdf_pages)
    for text in texts:
        embedded_query = embeddings_model.embed_query(text)
        client.upsert(
            collection_name="RAG_Embedding",
            points=[
                models.PointStruct(
                    id=str(uuid.uuid1()),
                    payload={"guide_text": text},
                    vector=embedded_query,
                ),
            ],
        )

    question = data.get("text")

    if question:
        embedded_query = embeddings_model.embed_query(question)
        get_similarity_answer = client.query_points(
            collection_name="RAG_Embedding",
            query=embedded_query,
            limit=5,
            score_threshold=0.3,
        )

        # gather relevant context
        user_answer = ""
        for answer in get_similarity_answer.points:
            user_answer += answer.payload["guide_text"] + "\n"

        # prompt template
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a helpful assistant. Use the following context if it is relevant to answer the question. "
                    "If the context is not useful, ignore it and answer from your general knowledge. "
                    "Always return your response in strict JSON format like this:\n\n"
                    "{{\n"
                    '  "answer": "Your main answer text here",\n'
                    '  "sources": ["https://source1.com", "https://source2.com"]\n'
                    "}}\n\n"
                    "Do not include any text outside the JSON. "
                    "If you don’t have sources, return an empty list for 'sources'.\n\n"
                    "Context:\n{context}"
                ),
                ("human", "{question}"),
            ]
        )

        chain = prompt | llm
        answer = chain.invoke(
            {
                "context": user_answer,
                "question": question,
            }
        )
        response = json.loads(answer.content)
        print(response["answer"])
        print(response["sources"])
        return {"message": "user asked question!", "answer": response["answer"], "sources": response["sources"]}, 200

    else:
        return {"message": "user uploaded just the file"}, 200
