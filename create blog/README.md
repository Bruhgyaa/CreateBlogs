# AI Blog Generator

An intelligent blog generation tool powered by Google Gemini that creates high-quality blog content based on keywords and links. The application supports two distinct writing styles: Classic (casual, storytelling) and Professional (formal, business-oriented).

## Features

- **Dual Blog Styles**: Choose between Classic (casual) and Professional (formal) writing styles
- **Keyword Expansion**: Advanced Query Fan-Out tool expands keywords and links for richer content
- **Multi-Source Input**: Support for focus keywords, secondary keywords, video links, and other web resources
- **SEO-Optimized Output**: Structured content with proper headings, subheadings, and formatting
- **Real-time Generation**: Instant blog creation using Google's advanced Gemini language models

## Tech Stack

- **Backend**: Python FastAPI with Google Gemini API integration
- **Frontend**: Streamlit for clean, interactive user interface
- **APIs**: Google Gemini models, Serper API for web search
- **Query Expansion**: Custom Query Fan-Out implementation

## Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-blog-generator
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   - Copy `env_example.txt` to `.env`
   - Add your Gemini API key: `GEMINI_API_KEY=your_key_here`
   - Add your Serper API key: `SERPER_API_KEY=your_key_here`
   - Optionally set the model: `MODEL=gemini-1.5-flash`

4. **Run the application**
   ```bash
   # Start the FastAPI backend
   python start_backend.py
   
   # In another terminal, start the Streamlit frontend
   python start_frontend.py
   ```

5. **Access the application**
   - Backend API: http://localhost:8000
   - Frontend: http://localhost:8501

## Usage

1. **Select Blog Style**: Choose between Classic or Professional
2. **Enter Keywords**: Provide focus keywords and secondary keywords
3. **Add Links**: Include video links (YouTube) and other web resources
4. **Generate**: Click submit to create your blog
5. **Review**: Edit and refine the generated content as needed

## API Endpoints

- `POST /generate-blog`: Generate blog content based on input parameters
- `POST /expand-queries`: Expand keywords and links using Query Fan-Out
- `GET /health`: Health check endpoint

## Project Structure

```
ai-blog-generator/
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── services/
│   │   ├── openai_service.py      # Gemini API service
│   │   ├── query_expansion.py     # Query Fan-Out service
│   │   └── serpapi_service.py     # Serper API service
│   └── utils/
│       └── helpers.py
├── frontend/
│   └── app.py
├── requirements.txt
├── env_example.txt
└── README.md
```

## Contributing

Feel free to submit issues and enhancement requests!

## License

MIT License
