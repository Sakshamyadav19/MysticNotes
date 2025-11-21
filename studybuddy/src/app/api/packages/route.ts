import { NextResponse } from "next/server";
import { client } from "@/sanity/client";

const PACKAGES_QUERY = `*[_type == "studyPackage"] | order(createdAt desc) {
  _id,
  title,
  topic,
  createdAt,
  "slideCount": count(*[_type == "slide" && references(^._id)]),
  "quizCount": count(*[_type == "quizQuestion" && references(^._id)]),
  "flashcardCount": count(*[_type == "flashcard" && references(^._id)])
}`;

export async function GET() {
  try {
    // Check if Sanity is configured
    if (!process.env.NEXT_PUBLIC_SANITY_PROJECT_ID || process.env.NEXT_PUBLIC_SANITY_PROJECT_ID === "YOUR-PROJECT-ID") {
      return NextResponse.json(
        { 
          error: "Sanity is not configured. Please set NEXT_PUBLIC_SANITY_PROJECT_ID in your .env.local file.",
          packages: [] 
        },
        { status: 500 }
      );
    }

    const packages = await client.fetch(PACKAGES_QUERY, {}, {
      next: { revalidate: 30 }
    });
    
    return NextResponse.json({ packages: packages || [] });
  } catch (error: any) {
    console.error("Error fetching packages:", error);
    
    // Provide more helpful error messages
    let errorMessage = "Failed to fetch packages";
    if (error?.message?.includes("projectId")) {
      errorMessage = "Invalid Sanity project ID. Please check your .env.local file.";
    } else if (error?.message?.includes("dataset")) {
      errorMessage = "Invalid Sanity dataset. Please check your .env.local file.";
    } else if (error?.statusCode === 401) {
      errorMessage = "Sanity authentication failed. Please check your API token.";
    }
    
    return NextResponse.json(
      { error: errorMessage, packages: [] },
      { status: 500 }
    );
  }
}

