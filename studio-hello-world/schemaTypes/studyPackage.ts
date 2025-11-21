import { defineField, defineType } from 'sanity'

export const studyPackage = defineType({
  name: 'studyPackage',
  title: 'Study Package',
  type: 'document',
  fields: [
    defineField({
      name: 'title',
      type: 'string',
      validation: (rule) => rule.required(),
    }),
    defineField({
      name: 'topic',
      type: 'string',
    }),
    defineField({
      name: 'summary',
      type: 'text',
    }),
    defineField({
      name: 'slug',
      type: 'slug',
      options: { source: 'title' },
      validation: (rule) => rule.required(),
    }),
    defineField({
      name: 'createdAt',
      type: 'datetime',
      initialValue: () => new Date().toISOString(),
    }),
    defineField({
      name: 'slides',
      title: 'Slides',
      type: 'array',
      of: [{ type: 'reference', to: [{ type: 'slide' }] }],
    }),
    defineField({
      name: 'quizQuestions',
      title: 'Quiz Questions',
      type: 'array',
      of: [{ type: 'reference', to: [{ type: 'quizQuestion' }] }],
    }),
    defineField({
      name: 'flashcards',
      title: 'Flashcards',
      type: 'array',
      of: [{ type: 'reference', to: [{ type: 'flashcard' }] }],
    }),
    defineField({
      name: 'metadata',
      type: 'object',
      fields: [
        defineField({
          name: 'lightpandaPoints',
          type: 'array',
          of: [{ type: 'string' }],
        }),
        defineField({
          name: 'userContextExcerpt',
          type: 'text',
        }),
        defineField({
          name: 'cleanedContentExcerpt',
          title: 'Cleaned Content Excerpt',
          type: 'text',
        }),
        defineField({
          name: 'keyIdeas',
          title: 'Key Ideas',
          type: 'array',
          of: [{ type: 'string' }],
        }),
      ],
    }),
  ],
})

