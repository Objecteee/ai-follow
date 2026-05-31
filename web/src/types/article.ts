export interface Article {
  id: string;
  source_id: string;
  title: string;
  summary: string;
  author: string;
  source_name: string;
  published_at: string;
  original_url: string;
  cover_image?: string;
  tags: string[];
  content_html: string;
  score?: number;
}

export interface PaginatedArticles {
  data: Article[];
  pagination: {
    page: number;
    limit: number;
    total: number;
    totalPages: number;
  };
}
