import asyncio
import os
from dotenv import load_dotenv
from agents.client_factory import ClientFactory
from chains.blog_writer_chain import BlogWriterChain


async def main():
    load_dotenv()
    
    print("🚀 Initializing Tech Blog Writer Agent")
    
    try:
        # Create appropriate client based on environment configuration
        ai_client = ClientFactory.create_client()
        client_info = ClientFactory.get_client_info()
        
        print(f"🔧 Mode: {client_info['mode']} ({client_info['type']})")
        print(f"📝 Description: {client_info['description']}")
        
        blog_chain = BlogWriterChain(ai_client)
        
        print("\n" + "="*60)
        print("📝 TECH BLOG WRITER AGENT")
        print("="*60)
        
        topic = input("\n📌 Enter blog topic: ").strip()
        if not topic:
            print("❌ Topic is required!")
            return
        
        target_audience = input("👥 Target audience (optional): ").strip() or None
        style_guide = input("🎨 Writing style (optional): ").strip() or None
        
        word_count_input = input("📏 Target word count (default 1500): ").strip()
        word_count = int(word_count_input) if word_count_input.isdigit() else 1500
        
        keywords_input = input("🔍 SEO keywords (comma-separated, optional): ").strip()
        keywords = [k.strip() for k in keywords_input.split(",")] if keywords_input else None
        
        print(f"\n🎯 Generating blog post...")
        print(f"Topic: {topic}")
        print(f"Audience: {target_audience or 'general tech audience'}")
        print(f"Style: {style_guide or 'professional and engaging'}")
        print(f"Target words: {word_count}")
        if keywords:
            print(f"Keywords: {', '.join(keywords)}")
        
        result = await blog_chain.generate_blog_post(
            topic=topic,
            target_audience=target_audience,
            style_guide=style_guide,
            word_count_target=word_count,
            seo_keywords=keywords
        )
        
        if result["success"]:
            print("\n🎉 Blog post generated successfully!")
            
            blog_content = result["blog_post"]
            metadata = result["metadata"]
            
            filename = f"blog_{topic.lower().replace(' ', '_').replace('/', '_')}.md"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(blog_content)
            
            print(f"💾 Blog post saved to: {filename}")
            print(f"📊 Word count: {metadata['word_count']}")
            print(f"✅ Steps completed: {metadata['steps_completed']}/5")
            
            print("\n📋 Validation Results:")
            for validation in metadata["validation_results"]:
                status = "✅" if validation["valid"] else "❌"
                print(f"  {status} {validation['gate']}")
            
        else:
            print(f"\n❌ Blog generation failed: {result['error']}")
            if "failed_gates" in result:
                print("\n🚨 Failed Quality Gates:")
                for gate in result["failed_gates"]:
                    print(f"  ❌ {gate['gate']}: {gate['message']}")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("\n🔧 Setup Instructions:")
        print("\n📱 FOR LOCAL TESTING (easier):")
        print("1. Get API key: https://makersuite.google.com/app/apikey")
        print("2. export USE_GEMINI_API=true")
        print("3. export GEMINI_API_KEY=your_api_key_here")
        print("\n☁️  FOR PRODUCTION DEPLOYMENT:")
        print("1. export USE_GEMINI_API=false")
        print("2. export GOOGLE_CLOUD_PROJECT=your-project-id")
        print("3. gcloud auth application-default login")
        print("4. gcloud services enable aiplatform.googleapis.com")


async def demo_example():
    """Demo function with predefined examples"""
    load_dotenv()
    
    try:
        ai_client = ClientFactory.create_client()
        client_info = ClientFactory.get_client_info()
        
        print(f"🔧 Demo Mode: {client_info['mode']} ({client_info['type']})")
        
        blog_chain = BlogWriterChain(ai_client)
        
        demo_topics = [
            {
                "topic": "Introduction to Microservices Architecture",
                "audience": "software developers",
                "style": "technical yet accessible",
                "word_count": 2000,
                "keywords": ["microservices", "architecture", "scalability", "containers"]
            },
            {
                "topic": "Machine Learning in Production: Best Practices",
                "audience": "ML engineers and data scientists", 
                "style": "practical and detailed",
                "word_count": 1800,
                "keywords": ["MLOps", "production", "deployment", "monitoring"]
            }
        ]
        
        for i, demo in enumerate(demo_topics, 1):
            print(f"\n{'='*60}")
            print(f"🎯 Demo {i}: {demo['topic']}")
            print('='*60)
            
            result = await blog_chain.generate_blog_post(**demo)
            
            if result["success"]:
                filename = f"demo_{i}_blog.md"
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(result["blog_post"])
                print(f"✅ Demo {i} completed! Saved to {filename}")
            else:
                print(f"❌ Demo {i} failed: {result['error']}")
    
    except Exception as e:
        print(f"❌ Demo failed: {str(e)}")


if __name__ == "__main__":
    print("🤖 Tech Blog Writer Agent")
    print("1. Interactive mode")
    print("2. Demo mode")
    
    choice = input("\nSelect mode (1 or 2): ").strip()
    
    if choice == "2":
        asyncio.run(demo_example())
    else:
        asyncio.run(main())