import {defineField, defineType} from 'sanity'

export const quizQuestion = defineType({
  name: 'quizQuestion',
  title: 'Quiz Question',
  type: 'document',
  fields: [
    defineField({
      name: 'question',
      type: 'string',
      validation: (rule) => rule.required(),
    }),
    defineField({
      name: 'options',
      type: 'array',
      of: [{type: 'string'}],
      validation: (rule) => rule.min(2).max(6),
    }),
    defineField({
      name: 'correctIndex',
      type: 'number',
      validation: (rule) => rule.min(0),
    }),
    defineField({
      name: 'explanation',
      type: 'text',
    }),
    defineField({
      name: 'difficulty',
      type: 'string',
      options: {
        list: [
          {title: 'Easy', value: 'easy'},
          {title: 'Medium', value: 'medium'},
          {title: 'Hard', value: 'hard'},
        ],
      },
    }),
    defineField({
      name: 'package',
      title: 'Parent Package',
      type: 'reference',
      to: [{type: 'studyPackage'}],
    }),
  ],
})

