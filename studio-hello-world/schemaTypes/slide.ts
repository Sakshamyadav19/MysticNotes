import { defineField, defineType } from 'sanity'

export const slide = defineType({
  name: 'slide',
  title: 'Slide',
  type: 'document',
  fields: [
    defineField({
      name: 'title',
      type: 'string',
      validation: (rule) => rule.required(),
    }),
    defineField({
      name: 'body',
      type: 'text',
    }),
    defineField({
      name: 'bulletPoints',
      type: 'array',
      of: [{ type: 'string' }],
    }),
    defineField({
      name: 'callout',
      type: 'string',
    }),
    defineField({
      name: 'slideImage',
      type: 'image',
      fields: [
        defineField({
          name: 'promptForImage',
          title: 'Image Prompt',
          type: 'text',
          rows: 2,
        }),
      ],
      options: {
        aiAssist: {
          imageInstructionField: 'promptForImage',
        },
      },
    }),
    defineField({
      name: 'order',
      type: 'number',
    }),
    defineField({
      name: 'package',
      title: 'Parent Package',
      type: 'reference',
      to: [{ type: 'studyPackage' }],
    }),
  ],
})

