import {defineField, defineType} from 'sanity'

export const flashcard = defineType({
  name: 'flashcard',
  title: 'Flashcard',
  type: 'document',
  fields: [
    defineField({
      name: 'front',
      type: 'string',
      validation: (rule) => rule.required(),
    }),
    defineField({
      name: 'back',
      type: 'string',
      validation: (rule) => rule.required(),
    }),
    defineField({
      name: 'tags',
      type: 'array',
      of: [{type: 'string'}],
    }),
    defineField({
      name: 'package',
      title: 'Parent Package',
      type: 'reference',
      to: [{type: 'studyPackage'}],
    }),
  ],
})

